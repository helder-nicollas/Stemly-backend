from dataclasses import dataclass


@dataclass(frozen=True)
class Stem:
    type: str
    music_title: str
    file_path: str
    stream_path: str
