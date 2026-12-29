from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class GetProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    created_at: datetime
