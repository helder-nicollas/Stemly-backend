from abc import ABC, abstractmethod
from typing import BinaryIO


class AudioInspector(ABC):
    @abstractmethod
    def duration_seconds(self, content: BinaryIO, extension: str) -> float | None: ...
