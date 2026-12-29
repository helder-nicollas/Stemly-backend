from uuid import UUID

from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.features.change_time_signature.types.analyzed_beats import AnalyzedBeats
from app.features.change_time_signature.types.change_time_signature_repository import (
    ChangeTimeSignatureRepository,
)
from app.features.detect_beats.types.time_signature import TimeSignature


class SqlChangeTimeSignatureRepository(ChangeTimeSignatureRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find_beats(self, music_id: UUID, user_id: UUID) -> AnalyzedBeats | None:
        with self._session_factory() as session:
            row = session.execute(
                select(MusicModel.beats, MusicModel.downbeat_scores).where(
                    MusicModel.id == music_id, MusicModel.user_id == user_id
                )
            ).one_or_none()
            if row is None:
                return None
            return AnalyzedBeats(beats=row.beats, downbeat_scores=row.downbeat_scores)

    def save(
        self, music_id: UUID, signature: TimeSignature, downbeats: list[float]
    ) -> None:
        with self._session_factory.begin() as session:
            session.execute(
                update(MusicModel)
                .where(MusicModel.id == music_id)
                .values(time_signature=signature, downbeats=downbeats)
            )
