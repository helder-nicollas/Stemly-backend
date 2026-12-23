from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class SeparationNotFoundError(Exception):
    """A separação não existe ou pertence a outro usuário."""


@dataclass(frozen=True)
class SeparationDetails:
    id: UUID
    music_id: UUID
    title: str
    status: str
    error_message: str | None
    stems: list[str]


class GetSeparationRepository(Protocol):
    def find(self, separation_id: UUID, user_id: UUID) -> SeparationDetails | None: ...


class GetSeparationUseCase:
    def __init__(self, repository: GetSeparationRepository) -> None:
        self._repository = repository

    def execute(self, separation_id: UUID, user_id: UUID) -> SeparationDetails:
        separation = self._repository.find(separation_id, user_id)
        if separation is None:
            raise SeparationNotFoundError
        return separation
