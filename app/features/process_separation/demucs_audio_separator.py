from pathlib import Path

from demucs.api import Separator, save_audio


class DemucsAudioSeparator:
    def __init__(self) -> None:
        self._separators: dict[str, Separator] = {}

    def separate(self, source: Path, output_dir: Path, model: str) -> dict[str, Path]:
        if model not in self._separators:
            self._separators[model] = Separator(model=model)
        separator = self._separators[model]
        _, stems = separator.separate_audio_file(source)

        paths = {}
        for name, audio in stems.items():
            path = output_dir / f"{name}.wav"
            save_audio(audio, str(path), samplerate=separator.samplerate)
            paths[name] = path
        return paths
