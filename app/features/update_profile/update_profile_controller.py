from uuid import UUID

from pydantic import BaseModel

from app.features.get_profile.get_profile_controller import GetProfileResponse
from app.features.register_user.register_user_controller import Name
from app.features.update_profile.update_profile_use_case import UpdateProfileUseCase


class UpdateProfileRequest(BaseModel):
    name: Name


class UpdateProfileController:
    def __init__(self, use_case: UpdateProfileUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID, body: UpdateProfileRequest) -> GetProfileResponse:
        profile = self._use_case.execute(user_id, body.name)
        return GetProfileResponse.model_validate(profile)
