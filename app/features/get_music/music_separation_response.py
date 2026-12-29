from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MusicSeparationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    model: str
    status: str
    error_message: str | None
    created_at: datetime
    finished_at: datetime | None
    stems: list[str]
