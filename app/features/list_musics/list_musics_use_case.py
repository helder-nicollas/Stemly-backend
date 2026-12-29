from uuid import UUID

from app.features.list_musics.types.list_musics_repository import ListMusicsRepository
from app.features.list_musics.types.music_summary import MusicSummary


class ListMusicsUseCase:
    def __init__(self, repository: ListMusicsRepository) -> None:
        self._repository = repository

    def execute(self, user_id: UUID) -> list[MusicSummary]:
        return self._repository.list_by_user(user_id)
