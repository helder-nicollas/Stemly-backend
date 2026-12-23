from uuid import UUID

from app.features.delete_music.delete_music_use_case import DeleteMusicUseCase


class DeleteMusicController:
    def __init__(self, use_case: DeleteMusicUseCase) -> None:
        self._use_case = use_case

    def handle(self, music_id: UUID, user_id: UUID) -> None:
        self._use_case.execute(music_id, user_id)
