from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class StemFiles:
    download: Path
    stream: Path
