from uuid import UUID

from app.features.get_profile.types.profile import Profile
from app.features.update_profile.types.update_profile_repository import (
    UpdateProfileRepository,
)


class UpdateProfileUseCase:
    def __init__(self, repository: UpdateProfileRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID, name: str) -> Profile:
        return self._repository.rename(user_id, name)
