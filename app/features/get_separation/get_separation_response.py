from uuid import UUID

from pydantic import BaseModel, ConfigDict


class GetSeparationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    music_id: UUID
    title: str
    status: str
    error_message: str | None
    stems: list[str]
