from uuid import UUID

from sqlalchemy import exists, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.features.detect_beats.types.detect_beats_repository import (
    DetectBeatsRepository,
)
from app.features.detect_beats.types.original_music import OriginalMusic
from app.features.detect_beats.types.rhythm import Rhythm


class SqlDetectBeatsRepository(DetectBeatsRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save(self, music_id: UUID, rhythm: Rhythm) -> None:
        with self._session_factory.begin() as session:
            session.execute(
                update(MusicModel)
                .where(MusicModel.id == music_id)
                .values(
                    beats=rhythm.beats,
                    downbeats=rhythm.downbeats,
                    downbeat_scores=rhythm.downbeat_scores,
                    time_signature=rhythm.time_signature,
                )
            )

    def list_missing(self) -> list[OriginalMusic]:
        """As músicas já separadas sem análise, ou com uma de antes da fórmula."""
        with self._session_factory() as session:
            rows = session.execute(
                select(MusicModel.id, MusicModel.file_path).where(
                    MusicModel.downbeat_scores.is_(None),
                    exists().where(
                        SeparationModel.music_id == MusicModel.id,
                        SeparationModel.status == "completed",
                    ),
                )
            )
            return [OriginalMusic(id=row.id, file_path=row.file_path) for row in rows]
