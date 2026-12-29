from uuid import UUID

from app.features.get_profile.types.get_profile_repository import GetProfileRepository
from app.features.get_profile.types.profile import Profile


class GetProfileUseCase:
    def __init__(self, repository: GetProfileRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID) -> Profile:
        return self._repository.get(user_id)
