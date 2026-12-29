from uuid import UUID

from app.features.get_profile.get_profile_response import GetProfileResponse
from app.features.get_profile.get_profile_use_case import GetProfileUseCase


class GetProfileController:
    def __init__(self, use_case: GetProfileUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID) -> GetProfileResponse:
        return GetProfileResponse.model_validate(self._use_case.execute(user_id))
