from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import MusicModel


class SqlGetAccountUsageRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def list_music_ids(self, user_id: UUID) -> list[UUID]:
        with self._session_factory() as session:
            return list(
                session.scalars(
                    select(MusicModel.id).where(MusicModel.user_id == user_id)
                )
            )
