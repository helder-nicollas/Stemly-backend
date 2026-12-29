from abc import ABC, abstractmethod
from uuid import UUID

from app.features.detect_beats.types.rhythm import Rhythm


class DetectBeatsRepository(ABC):
    @abstractmethod
    def save(self, music_id: UUID, rhythm: Rhythm) -> None: ...
