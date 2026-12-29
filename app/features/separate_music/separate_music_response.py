from uuid import UUID

from pydantic import BaseModel


class SeparateMusicResponse(BaseModel):
    separation_id: UUID
    music_id: UUID
    status: str
