from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import MusicModel, SeparationModel, StemModel
from app.features.get_stem.get_stem_use_case import Stem


class SqlGetStemRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem | None:
        with self._session_factory() as session:
            row = session.execute(
                select(StemModel, MusicModel.title)
                .join(SeparationModel, SeparationModel.id == StemModel.separation_id)
                .join(MusicModel, MusicModel.id == SeparationModel.music_id)
                .where(
                    StemModel.separation_id == separation_id,
                    StemModel.type == type,
                    MusicModel.user_id == user_id,
                )
            ).first()
            if row is None:
                return None
            stem, title = row
            return Stem(
                type=stem.type,
                music_title=title,
                file_path=stem.file_path,
                stream_path=stem.stream_path,
            )
