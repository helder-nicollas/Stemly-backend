from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from soundfile import SoundFile

from app.features.get_stem.soundfile_wav import SoundFileWav
from app.features.get_stem.types.wav_converter import WavConverter


class SoundFileWavConverter(WavConverter):
    @contextmanager
    def open(self, source: Path) -> Iterator[SoundFileWav]:
        with SoundFile(source) as audio:
            yield SoundFileWav(audio)
