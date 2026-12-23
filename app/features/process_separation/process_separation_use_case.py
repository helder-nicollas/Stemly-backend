import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class StartedSeparation:
    id: UUID
    music_id: UUID
    model: str
    original_path: str


class AudioSeparator(Protocol):
    def separate(
        self, source: Path, output_dir: Path, model: str
    ) -> dict[str, Path]: ...


class StemStorage(Protocol):
    def absolute(self, file_path: str) -> Path: ...

    def stems_dir(self, music_id: UUID, separation_id: UUID) -> Path: ...

    def relative_stems(self, stems: dict[str, Path]) -> dict[str, str]: ...

    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None: ...


class ProcessSeparationRepository(Protocol):
    def start(self, separation_id: UUID) -> StartedSeparation | None: ...

    def complete(self, separation_id: UUID, stems: dict[str, str]) -> None: ...

    def fail(self, separation_id: UUID, message: str) -> None: ...


class ProcessSeparationUseCase:
    def __init__(
        self,
        repository: ProcessSeparationRepository,
        storage: StemStorage,
        separator: AudioSeparator,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._separator = separator

    def execute(self, separation_id: UUID) -> None:
        separation = self._repository.start(separation_id)
        if separation is None:
            # A fila pode entregar o mesmo pedido duas vezes. O segundo é ignorado.
            logger.info("Nada a fazer para %s", separation_id)
            return

        logger.info("Separando %s", separation.id)
        try:
            output_dir = self._storage.stems_dir(separation.music_id, separation.id)
            stems = self._separator.separate(
                self._storage.absolute(separation.original_path),
                output_dir,
                separation.model,
            )
        except Exception:
            # O detalhe técnico fica no log; o usuário recebe uma mensagem simples.
            logger.exception("Falha ao separar %s", separation.id)
            self._storage.delete_stems(separation.music_id, separation.id)
            self._repository.fail(separation.id, "Não foi possível separar a música")
            return

        self._repository.complete(separation.id, self._storage.relative_stems(stems))
        logger.info("Pronta: %s", separation.id)
