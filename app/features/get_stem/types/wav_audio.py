from abc import ABC, abstractmethod
from collections.abc import Iterator


class WavAudio(ABC):
    # O tamanho do arquivo WAV, em bytes.
    size: int

    @abstractmethod
    def chunks(self) -> Iterator[bytes]: ...
