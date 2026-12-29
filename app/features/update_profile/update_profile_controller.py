from uuid import UUID

from app.features.get_profile.get_profile_response import GetProfileResponse
from app.features.update_profile.update_profile_request import UpdateProfileRequest
from app.features.update_profile.update_profile_use_case import UpdateProfileUseCase


class UpdateProfileController:
    def __init__(self, use_case: UpdateProfileUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID, body: UpdateProfileRequest) -> GetProfileResponse:
        profile = self._use_case.execute(user_id, body.name)
        return GetProfileResponse.model_validate(profile)
