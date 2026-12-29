from dataclasses import dataclass


@dataclass(frozen=True)
class SeparatedMusic:
    title: str
    stem_paths: dict[str, str]
