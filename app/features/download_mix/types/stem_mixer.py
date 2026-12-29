from abc import ABC, abstractmethod
from pathlib import Path


class StemMixer(ABC):
    @abstractmethod
    def mix(self, volumes: dict[Path, float]) -> bytes: ...
