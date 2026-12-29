from abc import ABC, abstractmethod
from pathlib import Path

from app.features.process_separation.types.stem_files import StemFiles


class AudioSeparator(ABC):
    @abstractmethod
    def separate(
        self, source: Path, output_dir: Path, model: str
    ) -> dict[str, StemFiles]:
        """Lança DamagedAudioError quando o problema é o arquivo enviado."""
