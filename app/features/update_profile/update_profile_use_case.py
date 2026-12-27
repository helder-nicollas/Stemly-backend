from typing import Protocol
from uuid import UUID

from app.features.get_profile.get_profile_use_case import Profile


class UpdateProfileRepository(Protocol):
    def rename(self, user_id: UUID, name: str) -> Profile: ...


class UpdateProfileUseCase:
    def __init__(self, repository: UpdateProfileRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID, name: str) -> Profile:
        return self._repository.rename(user_id, name)
