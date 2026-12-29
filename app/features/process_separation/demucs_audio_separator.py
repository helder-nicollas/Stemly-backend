from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import soundfile
from demucs.api import LoadAudioError, Separator, save_audio
from torch import Tensor

from app.features.process_separation.errors.damaged_audio_error import (
    DamagedAudioError,
)
from app.features.process_separation.types.audio_separator import AudioSeparator
from app.features.process_separation.types.stem_files import StemFiles
from app.utils.run_on_best_device import run_on_best_device

MP3_BITRATE = 192


class DemucsAudioSeparator(AudioSeparator):
    def __init__(self) -> None:
        self._separators: dict[str, Separator] = {}

    def separate(
        self, source: Path, output_dir: Path, model: str
    ) -> dict[str, StemFiles]:
        if model not in self._separators:
            self._separators[model] = Separator(model=model)
        separator = self._separators[model]

        def run(device: str) -> dict[str, Tensor]:
            separator.update_parameter(device=device)
            _, stems = separator.separate_audio_file(source)
            return stems

        try:
            stems = run_on_best_device(run)
        except LoadAudioError as error:
            raise DamagedAudioError from error

        # Uma faixa pode passar do volume máximo do arquivo e distorcer. A redução é
        # a mesma para todas, para o equilíbrio entre elas continuar o da música.
        peak = max(audio.abs().max().item() for audio in stems.values())
        scale = 1 / max(1.01 * peak, 1)

        def save(name: str) -> StemFiles:
            files = StemFiles(
                download=output_dir / f"{name}.flac", stream=output_dir / f"{name}.mp3"
            )
            audio = stems[name] * scale
            # O mesmo som de um WAV de 16 bits, em pouco mais de um terço do espaço.
            soundfile.write(
                files.download,
                audio.T.cpu().numpy(),
                separator.samplerate,
                subtype="PCM_16",
            )
            save_audio(
                audio,
                files.stream,
                separator.samplerate,
                bitrate=MP3_BITRATE,
                clip="none",
            )
            return files

        with ThreadPoolExecutor() as executor:
            return dict(zip(stems, executor.map(save, stems), strict=True))
