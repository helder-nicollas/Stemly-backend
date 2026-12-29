from abc import ABC, abstractmethod

from app.features.detect_beats.types.original_music import OriginalMusic


class BeatAnalysis(ABC):
    @abstractmethod
    def execute(self, music: OriginalMusic) -> bool: ...
