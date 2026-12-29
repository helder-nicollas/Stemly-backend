from app.database.session import SessionFactory
from app.features.get_music.get_music_controller import GetMusicController
from app.features.get_music.get_music_repository import SqlGetMusicRepository
from app.features.get_music.get_music_use_case import GetMusicUseCase


def build_get_music_controller() -> GetMusicController:
    return GetMusicController(GetMusicUseCase(SqlGetMusicRepository(SessionFactory)))
