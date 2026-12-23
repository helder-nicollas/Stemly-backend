from sqlalchemy import delete
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import MusicModel, SeparationModel
from app.features.separate_music.separate_music_use_case import (
    NewMusic,
    QueuedSeparation,
)


class SqlSeparateMusicRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def create(self, music: NewMusic, model: str) -> QueuedSeparation:
        # Uma transação só: ou grava a música e o pedido, ou não grava nada.
        with self._session_factory.begin() as session:
            session.add(
                MusicModel(
                    id=music.id,
                    user_id=music.user_id,
                    title=music.title,
                    original_filename=music.original_filename,
                    file_path=music.file_path,
                    duration_seconds=music.duration_seconds,
                )
            )
            session.flush()
            separation = SeparationModel(
                music_id=music.id, model=model, status="queued"
            )
            session.add(separation)
            session.flush()
            return QueuedSeparation(
                id=separation.id, music_id=music.id, status=separation.status
            )

    def delete(self, separation: QueuedSeparation) -> None:
        with self._session_factory.begin() as session:
            session.execute(
                delete(SeparationModel).where(SeparationModel.id == separation.id)
            )
            session.execute(
                delete(MusicModel).where(MusicModel.id == separation.music_id)
            )
