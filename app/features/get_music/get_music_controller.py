from uuid import UUID

from app.features.get_music.get_music_response import GetMusicResponse
from app.features.get_music.get_music_use_case import GetMusicUseCase


class GetMusicController:
    def __init__(self, use_case: GetMusicUseCase) -> None:
        self._use_case = use_case

    def handle(self, music_id: UUID, user_id: UUID) -> GetMusicResponse:
        music = self._use_case.execute(music_id, user_id)
        return GetMusicResponse.model_validate(music)
