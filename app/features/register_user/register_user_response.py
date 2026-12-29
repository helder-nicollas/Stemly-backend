from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RegisterUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
