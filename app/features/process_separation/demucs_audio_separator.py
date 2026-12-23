from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from demucs.api import Separator, save_audio

from app.features.process_separation.process_separation_use_case import StemFiles

MP3_BITRATE = 192


class DemucsAudioSeparator:
    def __init__(self) -> None:
        self._separators: dict[str, Separator] = {}

    def separate(
        self, source: Path, output_dir: Path, model: str
    ) -> dict[str, StemFiles]:
        if model not in self._separators:
            self._separators[model] = Separator(model=model)
        separator = self._separators[model]
        _, stems = separator.separate_audio_file(source)

        # Uma faixa pode passar do volume máximo do arquivo e distorcer. A redução é
        # a mesma para todas, para o equilíbrio entre elas continuar o da música.
        peak = max(audio.abs().max().item() for audio in stems.values())
        scale = 1 / max(1.01 * peak, 1)

        def save(name: str) -> StemFiles:
            files = StemFiles(
                download=output_dir / f"{name}.wav", stream=output_dir / f"{name}.mp3"
            )
            audio = stems[name] * scale
            save_audio(audio, files.download, separator.samplerate, clip="none")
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
