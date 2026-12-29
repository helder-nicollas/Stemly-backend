from abc import ABC, abstractmethod
from pathlib import Path

from app.features.detect_beats.types.rhythm import Rhythm


class BeatDetector(ABC):
    @abstractmethod
    def detect(self, source: Path) -> Rhythm: ...
