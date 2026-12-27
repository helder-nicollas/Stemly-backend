from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager, ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID


class StemNotFoundError(Exception):
    """A faixa não existe ou pertence a outro usuário."""


@dataclass(frozen=True)
class Stem:
    type: str
    music_title: str
    file_path: str
    stream_path: str


@dataclass(frozen=True)
class StemDownload:
    name: str
    size: int
    chunks: Iterator[bytes]
    # Apaga a cópia temporária. Quem envia chama no fim, mesmo se o envio parar no meio.
    close: Callable[[], None]


class GetStemRepository(Protocol):
    def find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem | None: ...


class StemFileStorage(Protocol):
    def locate(self, file_path: str) -> Path | str: ...

    def local_copy(self, file_path: str) -> AbstractContextManager[Path]: ...


class WavAudio(Protocol):
    # O tamanho do arquivo WAV, em bytes.
    size: int

    def chunks(self) -> Iterator[bytes]: ...


class WavConverter(Protocol):
    def open(self, source: Path) -> AbstractContextManager[WavAudio]: ...


class GetStemUseCase:
    def __init__(
        self,
        repository: GetStemRepository,
        storage: StemFileStorage,
        converter: WavConverter,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._converter = converter

    def play(self, separation_id: UUID, type: str, user_id: UUID) -> Path | str:
        """O MP3, bem mais leve: um arquivo daqui ou o endereço dele na nuvem."""
        stem = self._find(separation_id, type, user_id)
        try:
            return self._storage.locate(stem.stream_path)
        except FileNotFoundError as error:
            raise StemNotFoundError from error

    def download(self, separation_id: UUID, type: str, user_id: UUID) -> StemDownload:
        """A faixa em WAV, com toda a qualidade, convertida enquanto é enviada."""
        stem = self._find(separation_id, type, user_id)
        # Abre o arquivo antes de responder, para uma falha ainda virar um erro HTTP.
        with ExitStack() as resources:
            try:
                source = resources.enter_context(
                    self._storage.local_copy(stem.file_path)
                )
            except FileNotFoundError as error:
                raise StemNotFoundError from error
            wav = resources.enter_context(self._converter.open(source))
            return StemDownload(
                name=f"{stem.music_title} - {stem.type}.wav",
                size=wav.size,
                chunks=wav.chunks(),
                # Deu tudo certo: o arquivo continua aberto até o envio terminar.
                close=resources.pop_all().close,
            )

    def _find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem:
        stem = self._repository.find(separation_id, type, user_id)
        if stem is None:
            raise StemNotFoundError
        return stem
