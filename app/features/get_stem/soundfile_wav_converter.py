import struct
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from soundfile import SoundFile

BLOCK_FRAMES = 2**16
BYTES_PER_SAMPLE = 2


class SoundFileWav:
    """Lê um áudio aos poucos e o entrega como um arquivo WAV de 16 bits."""

    def __init__(self, audio: SoundFile) -> None:
        self._audio = audio
        self._header = self._build_header()
        self.size = len(self._header) + self._data_size

    def chunks(self) -> Iterator[bytes]:
        yield self._header
        for block in self._audio.blocks(BLOCK_FRAMES, dtype="int16"):
            yield block.astype("<i2", copy=False).tobytes()

    @property
    def _frame_size(self) -> int:
        return self._audio.channels * BYTES_PER_SAMPLE

    @property
    def _data_size(self) -> int:
        return self._audio.frames * self._frame_size

    def _build_header(self) -> bytes:
        # O módulo wave do Python precisa voltar ao início do arquivo para escrever o
        # tamanho, e em um envio aos poucos isso não dá.
        pcm = 1
        rate = self._audio.samplerate
        audio_format = struct.pack(
            "<HHIIHH",
            pcm,
            self._audio.channels,
            rate,
            rate * self._frame_size,
            self._frame_size,
            BYTES_PER_SAMPLE * 8,
        )
        chunks = b"WAVEfmt " + struct.pack("<I", len(audio_format)) + audio_format
        chunks += b"data" + struct.pack("<I", self._data_size)
        return b"RIFF" + struct.pack("<I", len(chunks) + self._data_size) + chunks


class SoundFileWavConverter:
    @contextmanager
    def open(self, source: Path) -> Iterator[SoundFileWav]:
        with SoundFile(source) as audio:
            yield SoundFileWav(audio)
