from abc import ABC, abstractmethod
from uuid import UUID

from app.features.change_beats_per_bar.types.analyzed_beats import AnalyzedBeats


class ChangeBeatsPerBarRepository(ABC):
    @abstractmethod
    def find_beats(self, music_id: UUID, user_id: UUID) -> AnalyzedBeats | None: ...

    @abstractmethod
    def save(
        self, music_id: UUID, beats_per_bar: int, downbeats: list[float]
    ) -> None: ...
