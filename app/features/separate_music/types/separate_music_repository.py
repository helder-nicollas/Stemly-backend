from abc import ABC, abstractmethod

from app.features.separate_music.types.new_music import NewMusic
from app.features.separate_music.types.queued_separation import QueuedSeparation


class SeparateMusicRepository(ABC):
    @abstractmethod
    def create(self, music: NewMusic, model: str) -> QueuedSeparation: ...

    @abstractmethod
    def delete(self, separation: QueuedSeparation) -> None: ...
