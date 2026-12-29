from abc import ABC, abstractmethod
from uuid import UUID

from app.features.process_separation.types.started_separation import StartedSeparation
from app.features.process_separation.types.stem_paths import StemPaths


class ProcessSeparationRepository(ABC):
    @abstractmethod
    def start(self, separation_id: UUID) -> StartedSeparation | None: ...

    @abstractmethod
    def complete(self, separation_id: UUID, stems: dict[str, StemPaths]) -> None: ...

    @abstractmethod
    def fail(self, separation_id: UUID, message: str) -> None: ...
