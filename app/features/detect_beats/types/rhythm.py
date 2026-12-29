from dataclasses import dataclass, field

from app.features.detect_beats.types.time_signature import TimeSignature


@dataclass(frozen=True)
class Rhythm:
    """Tempos em segundos. Em uma música sem batida, tudo fica vazio."""

    beats: list[float] = field(default_factory=list)
    # As batidas que abrem cada compasso. Todas também estão em beats.
    downbeats: list[float] = field(default_factory=list)
    # Uma nota de 0 a 1 para cada batida: o quanto ela parece abrir um compasso.
    downbeat_scores: list[float] = field(default_factory=list)
    time_signature: TimeSignature | None = None
