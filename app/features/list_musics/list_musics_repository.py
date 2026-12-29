from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, defer, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.features.list_musics.types.list_musics_repository import ListMusicsRepository
from app.features.list_musics.types.music_summary import MusicSummary


class SqlListMusicsRepository(ListMusicsRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def list_by_user(self, user_id: UUID) -> list[MusicSummary]:
        latest_status = (
            select(SeparationModel.status)
            .where(SeparationModel.music_id == MusicModel.id)
            .order_by(SeparationModel.created_at.desc())
            .limit(1)
            .scalar_subquery()
        )
        with self._session_factory() as session:
            rows = session.execute(
                select(MusicModel, latest_status)
                .options(
                    # São centenas de números que a lista não usa.
                    defer(MusicModel.beats),
                    defer(MusicModel.downbeats),
                    defer(MusicModel.downbeat_scores),
                )
                .where(MusicModel.user_id == user_id)
                .order_by(MusicModel.created_at.desc())
            )
            return [
                MusicSummary(
                    id=music.id,
                    title=music.title,
                    duration_seconds=music.duration_seconds,
                    created_at=music.created_at,
                    status=status,
                )
                for music, status in rows
            ]
