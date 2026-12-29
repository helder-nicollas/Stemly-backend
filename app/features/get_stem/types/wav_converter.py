from abc import ABC, abstractmethod
from contextlib import AbstractContextManager
from pathlib import Path

from app.features.get_stem.types.wav_audio import WavAudio


class WavConverter(ABC):
    @abstractmethod
    def open(self, source: Path) -> AbstractContextManager[WavAudio]: ...
