from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import MusicModel, SeparationModel
from app.features.delete_music.delete_music_use_case import DeleteResult


class SqlDeleteMusicRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def delete_unless_processing(self, music_id: UUID, user_id: UUID) -> DeleteResult:
        with self._session_factory.begin() as session:
            music = session.scalar(
                select(MusicModel.id)
                .where(MusicModel.id == music_id, MusicModel.user_id == user_id)
                .with_for_update()
            )
            if music is None:
                return DeleteResult.NOT_FOUND

            # A trava impede o worker de começar entre esta consulta e o DELETE.
            statuses = session.scalars(
                select(SeparationModel.status)
                .where(SeparationModel.music_id == music_id)
                .with_for_update()
            ).all()
            if "processing" in statuses:
                return DeleteResult.PROCESSING

            # As separações e as faixas saem junto, pelo ON DELETE CASCADE.
            session.execute(delete(MusicModel).where(MusicModel.id == music_id))
            return DeleteResult.DELETED
