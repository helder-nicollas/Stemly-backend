from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.get_music.music_separation_response import MusicSeparationResponse


class GetMusicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    original_filename: str
    duration_seconds: float
    created_at: datetime
    # Para o metrônomo. null: sem análise. Lista vazia: música sem batida.
    beats: list[float] | None
    downbeats: list[float] | None
    time_signature: str | None
    separations: list[MusicSeparationResponse]
