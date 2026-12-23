from uuid import UUID

from fastapi import UploadFile
from pydantic import BaseModel

from app.features.separate_music.separate_music_use_case import SeparateMusicUseCase


class SeparateMusicResponse(BaseModel):
    separation_id: UUID
    music_id: UUID
    status: str


class SeparateMusicController:
    """Traduz HTTP para o caso de uso, e o resultado de volta para HTTP."""

    def __init__(self, use_case: SeparateMusicUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID, file: UploadFile) -> SeparateMusicResponse:
        separation = self._use_case.execute(
            user_id=user_id,
            filename=file.filename or "",
            size=file.size or 0,
            content=file.file,
        )
        return SeparateMusicResponse(
            separation_id=separation.id,
            music_id=separation.music_id,
            status=separation.status,
        )
