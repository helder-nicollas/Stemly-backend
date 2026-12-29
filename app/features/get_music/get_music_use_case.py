from uuid import UUID

from app.features.get_music.errors.music_not_found_error import MusicNotFoundError
from app.features.get_music.types.get_music_repository import GetMusicRepository
from app.features.get_music.types.music_details import MusicDetails


class GetMusicUseCase:
    def __init__(self, repository: GetMusicRepository) -> None:
        self._repository = repository

    def execute(self, music_id: UUID, user_id: UUID) -> MusicDetails:
        music = self._repository.find(music_id, user_id)
        if music is None:
            raise MusicNotFoundError
        return music
