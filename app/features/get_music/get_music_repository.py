from collections import defaultdict
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.database.models.stem_model import StemModel
from app.features.get_music.types.get_music_repository import GetMusicRepository
from app.features.get_music.types.music_details import MusicDetails
from app.features.get_music.types.music_separation import MusicSeparation


class SqlGetMusicRepository(GetMusicRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find(self, music_id: UUID, user_id: UUID) -> MusicDetails | None:
        with self._session_factory() as session:
            music = session.scalar(
                select(MusicModel).where(
                    MusicModel.id == music_id, MusicModel.user_id == user_id
                )
            )
            if music is None:
                return None

            separations = session.scalars(
                select(SeparationModel)
                .where(SeparationModel.music_id == music_id)
                .order_by(SeparationModel.created_at.desc())
            ).all()
            stems = defaultdict(list)
            for stem in session.scalars(
                select(StemModel)
                .where(StemModel.separation_id.in_([s.id for s in separations]))
                .order_by(StemModel.type)
            ):
                stems[stem.separation_id].append(stem.type)

            return MusicDetails(
                id=music.id,
                title=music.title,
                original_filename=music.original_filename,
                duration_seconds=music.duration_seconds,
                created_at=music.created_at,
                beats=music.beats,
                downbeats=music.downbeats,
                time_signature=music.time_signature,
                separations=[
                    MusicSeparation(
                        id=separation.id,
                        model=separation.model,
                        status=separation.status,
                        error_message=separation.error_message,
                        created_at=separation.created_at,
                        finished_at=separation.finished_at,
                        stems=stems[separation.id],
                    )
                    for separation in separations
                ],
            )
