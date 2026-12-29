from contextlib import ExitStack
from pathlib import Path
from uuid import UUID

from app.features.get_stem.errors.stem_not_found_error import StemNotFoundError
from app.features.get_stem.types.get_stem_repository import GetStemRepository
from app.features.get_stem.types.stem import Stem
from app.features.get_stem.types.stem_download import StemDownload
from app.features.get_stem.types.wav_converter import WavConverter
from app.services.music_storage.types.music_storage import MusicStorage


class GetStemUseCase:
    def __init__(
        self,
        repository: GetStemRepository,
        storage: MusicStorage,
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
