from app.database.session import SessionFactory
from app.features.delete_music.delete_music_controller import DeleteMusicController
from app.features.delete_music.delete_music_repository import SqlDeleteMusicRepository
from app.features.delete_music.delete_music_use_case import DeleteMusicUseCase
from app.services.music_storage.get_music_storage import get_music_storage


def build_delete_music_controller() -> DeleteMusicController:
    return DeleteMusicController(
        DeleteMusicUseCase(
            SqlDeleteMusicRepository(SessionFactory), get_music_storage()
        )
    )
