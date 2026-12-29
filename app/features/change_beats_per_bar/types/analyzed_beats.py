from dataclasses import dataclass


@dataclass(frozen=True)
class AnalyzedBeats:
    beats: list[float] | None
    downbeat_scores: list[float] | None
