from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.database.models.stem_model import StemModel
from app.features.get_separation.types.get_separation_repository import (
    GetSeparationRepository,
)
from app.features.get_separation.types.separation_details import SeparationDetails


class SqlGetSeparationRepository(GetSeparationRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find(self, separation_id: UUID, user_id: UUID) -> SeparationDetails | None:
        with self._session_factory() as session:
            row = session.execute(
                select(SeparationModel, MusicModel.title)
                .join(MusicModel, MusicModel.id == SeparationModel.music_id)
                .where(
                    SeparationModel.id == separation_id, MusicModel.user_id == user_id
                )
            ).first()
            if row is None:
                return None
            separation, title = row
            stems = session.scalars(
                select(StemModel.type)
                .where(StemModel.separation_id == separation_id)
                .order_by(StemModel.type)
            )
            return SeparationDetails(
                id=separation.id,
                music_id=separation.music_id,
                title=title,
                status=separation.status,
                error_message=separation.error_message,
                stems=list(stems),
            )
