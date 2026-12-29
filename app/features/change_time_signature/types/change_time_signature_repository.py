from abc import ABC, abstractmethod
from uuid import UUID

from app.features.change_time_signature.types.analyzed_beats import AnalyzedBeats
from app.features.detect_beats.types.time_signature import TimeSignature


class ChangeTimeSignatureRepository(ABC):
    @abstractmethod
    def find_beats(self, music_id: UUID, user_id: UUID) -> AnalyzedBeats | None: ...

    @abstractmethod
    def save(
        self, music_id: UUID, signature: TimeSignature, downbeats: list[float]
    ) -> None: ...
