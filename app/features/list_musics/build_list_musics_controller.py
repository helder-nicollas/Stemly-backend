from app.database.session import SessionFactory
from app.features.list_musics.list_musics_controller import ListMusicsController
from app.features.list_musics.list_musics_repository import SqlListMusicsRepository
from app.features.list_musics.list_musics_use_case import ListMusicsUseCase


def build_list_musics_controller() -> ListMusicsController:
    return ListMusicsController(
        ListMusicsUseCase(SqlListMusicsRepository(SessionFactory))
    )
