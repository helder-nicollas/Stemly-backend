from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID


class MusicNotFoundError(Exception):
    """A música não existe ou pertence a outro usuário."""


@dataclass(frozen=True)
class MusicSeparation:
    id: UUID
    model: str
    status: str
    error_message: str | None
    created_at: datetime
    finished_at: datetime | None
    stems: list[str]


@dataclass(frozen=True)
class MusicDetails:
    id: UUID
    title: str
    original_filename: str
    duration_seconds: float
    created_at: datetime
    beats: list[float] | None
    downbeats: list[float] | None
    time_signature: str | None
    separations: list[MusicSeparation]


class GetMusicRepository(Protocol):
    def find(self, music_id: UUID, user_id: UUID) -> MusicDetails | None: ...


class GetMusicUseCase:
    def __init__(self, repository: GetMusicRepository) -> None:
        self._repository = repository

    def execute(self, music_id: UUID, user_id: UUID) -> MusicDetails:
        music = self._repository.find(music_id, user_id)
        if music is None:
            raise MusicNotFoundError
        return music
