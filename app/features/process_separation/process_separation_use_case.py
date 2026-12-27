import logging
from contextlib import AbstractContextManager
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol
from uuid import UUID

from app.features.detect_beats.detect_beats_use_case import OriginalMusic

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StartedSeparation:
    id: UUID
    music_id: UUID
    model: str
    original_path: str


@dataclass(frozen=True)
class StemFiles:
    download: Path
    stream: Path


@dataclass(frozen=True)
class StemPaths:
    file_path: str
    stream_path: str


class AudioSeparator(Protocol):
    def separate(
        self, source: Path, output_dir: Path, model: str
    ) -> dict[str, StemFiles]: ...


class BeatAnalysis(Protocol):
    def execute(self, music: OriginalMusic) -> bool: ...


class StemStorage(Protocol):
    def local_copy(self, file_path: str) -> AbstractContextManager[Path]: ...

    def save_stem(self, music_id: UUID, separation_id: UUID, source: Path) -> str: ...

    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None: ...


class ProcessSeparationRepository(Protocol):
    def start(self, separation_id: UUID) -> StartedSeparation | None: ...

    def complete(self, separation_id: UUID, stems: dict[str, StemPaths]) -> None: ...

    def fail(self, separation_id: UUID, message: str) -> None: ...


class ProcessSeparationUseCase:
    def __init__(
        self,
        repository: ProcessSeparationRepository,
        storage: StemStorage,
        separator: AudioSeparator,
        beat_analysis: BeatAnalysis,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._separator = separator
        self._beat_analysis = beat_analysis

    def execute(self, separation_id: UUID) -> None:
        separation = self._repository.start(separation_id)
        if separation is None:
            # A fila pode entregar o mesmo pedido duas vezes. O segundo é ignorado.
            logger.info("Nada a fazer para %s", separation_id)
            return

        logger.info("Separando %s", separation.id)
        try:
            stems = self._separate(separation)
        except Exception:
            # O detalhe técnico fica no log; o usuário recebe uma mensagem simples.
            logger.exception("Falha ao separar %s", separation.id)
            # O banco vem primeiro: se o armazenamento caiu, apagar também falha, e a
            # música não pode ficar presa em "processing".
            self._repository.fail(separation.id, "Não foi possível separar a música")
            self._storage.delete_stems(separation.music_id, separation.id)
            return

        # Antes de concluir, para o metrônomo já existir quando a música ficar pronta.
        # Se falhar, a separação continua valendo.
        self._beat_analysis.execute(
            OriginalMusic(id=separation.music_id, file_path=separation.original_path)
        )

        self._repository.complete(separation.id, stems)
        logger.info("Pronta: %s", separation.id)

    def _separate(self, separation: StartedSeparation) -> dict[str, StemPaths]:
        """Separa em uma pasta temporária e guarda as faixas no armazenamento."""

        def save(path: Path) -> str:
            return self._storage.save_stem(separation.music_id, separation.id, path)

        with (
            self._storage.local_copy(separation.original_path) as source,
            TemporaryDirectory(prefix="stemly-") as folder,
        ):
            stems = self._separator.separate(source, Path(folder), separation.model)
            return {
                name: StemPaths(
                    file_path=save(files.download), stream_path=save(files.stream)
                )
                for name, files in stems.items()
            }
