from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class Profile:
    id: UUID
    name: str
    email: str
    created_at: datetime


class GetProfileRepository(Protocol):
    def get(self, user_id: UUID) -> Profile: ...


class GetProfileUseCase:
    def __init__(self, repository: GetProfileRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID) -> Profile:
        return self._repository.get(user_id)
