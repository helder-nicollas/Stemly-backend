from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.get_music.get_music_use_case import GetMusicUseCase


class MusicSeparationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    model: str
    status: str
    error_message: str | None
    created_at: datetime
    finished_at: datetime | None
    stems: list[str]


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


class GetMusicController:
    def __init__(self, use_case: GetMusicUseCase) -> None:
        self._use_case = use_case

    def handle(self, music_id: UUID, user_id: UUID) -> GetMusicResponse:
        music = self._use_case.execute(music_id, user_id)
        return GetMusicResponse.model_validate(music)
