import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO

import sphn

from app.features.separate_music.types.audio_inspector import AudioInspector


class SphnAudioInspector(AudioInspector):
    def duration_seconds(self, content: BinaryIO, extension: str) -> float | None:
        """Devolve None quando o arquivo não é um áudio legível."""
        # O sphn só lê arquivos com caminho, e o do envio pode estar só na memória.
        with TemporaryDirectory(prefix="stemly-") as folder:
            path = Path(folder) / f"original{extension}"
            with path.open("wb") as file:
                shutil.copyfileobj(content, file)
            content.seek(0)
            return sphn.durations([str(path)])[0]
