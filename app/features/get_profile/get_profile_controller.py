from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.get_profile.get_profile_use_case import GetProfileUseCase


class GetProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str
    created_at: datetime


class GetProfileController:
    def __init__(self, use_case: GetProfileUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID) -> GetProfileResponse:
        return GetProfileResponse.model_validate(self._use_case.execute(user_id))
