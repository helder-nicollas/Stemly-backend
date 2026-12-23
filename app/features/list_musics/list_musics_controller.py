from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.list_musics.list_musics_use_case import ListMusicsUseCase


class MusicSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    duration_seconds: float
    created_at: datetime
    status: str | None


class ListMusicsController:
    def __init__(self, use_case: ListMusicsUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID) -> list[MusicSummaryResponse]:
        return [
            MusicSummaryResponse.model_validate(music)
            for music in self._use_case.execute(user_id)
        ]
