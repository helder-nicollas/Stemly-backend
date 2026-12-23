from pathlib import Path

import sphn


class SphnAudioInspector:
    def duration_seconds(self, path: Path) -> float | None:
        """Devolve None quando o arquivo não é um áudio legível."""
        return sphn.durations([str(path)])[0]
