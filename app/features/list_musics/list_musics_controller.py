from uuid import UUID

from app.features.list_musics.list_musics_use_case import ListMusicsUseCase
from app.features.list_musics.music_summary_response import MusicSummaryResponse


class ListMusicsController:
    def __init__(self, use_case: ListMusicsUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID) -> list[MusicSummaryResponse]:
        return [
            MusicSummaryResponse.model_validate(music)
            for music in self._use_case.execute(user_id)
        ]
