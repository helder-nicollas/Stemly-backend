from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from app.features.get_music.types.music_separation import MusicSeparation


@dataclass(frozen=True)
class MusicDetails:
    id: UUID
    title: str
    original_filename: str
    duration_seconds: float
    created_at: datetime
    beats: list[float] | None
    downbeats: list[float] | None
    time_signature: str | None
    separations: list[MusicSeparation]
