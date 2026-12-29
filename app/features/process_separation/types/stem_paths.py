from dataclasses import dataclass


@dataclass(frozen=True)
class StemPaths:
    file_path: str
    stream_path: str
