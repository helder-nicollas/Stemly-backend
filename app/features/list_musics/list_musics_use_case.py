from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class MusicSummary:
    id: UUID
    title: str
    duration_seconds: float
    created_at: datetime
    status: str | None


class ListMusicsRepository(Protocol):
    def list_by_user(self, user_id: UUID) -> list[MusicSummary]: ...


class ListMusicsUseCase:
    def __init__(self, repository: ListMusicsRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID) -> list[MusicSummary]:
        return self._repository.list_by_user(user_id)
