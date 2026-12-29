from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.database.models.stem_model import StemModel
from app.features.process_separation.types.process_separation_repository import (
    ProcessSeparationRepository,
)
from app.features.process_separation.types.started_separation import StartedSeparation
from app.features.process_separation.types.stem_paths import StemPaths


class SqlProcessSeparationRepository(ProcessSeparationRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def start(self, separation_id: UUID) -> StartedSeparation | None:
        """Devolve None se a separação não existe ou já terminou."""
        with self._session_factory.begin() as session:
            row = session.execute(
                select(SeparationModel, MusicModel.file_path)
                .join(MusicModel, MusicModel.id == SeparationModel.music_id)
                .where(
                    SeparationModel.id == separation_id,
                    # "processing" entra porque um worker pode ter caído no meio.
                    SeparationModel.status.in_(["queued", "processing"]),
                )
                .with_for_update(of=SeparationModel)
            ).first()
            if row is None:
                return None
            separation, file_path = row
            separation.status = "processing"
            separation.started_at = func.now()
            return StartedSeparation(
                id=separation.id,
                music_id=separation.music_id,
                model=separation.model,
                original_path=file_path,
            )

    def complete(self, separation_id: UUID, stems: dict[str, StemPaths]) -> None:
        with self._session_factory.begin() as session:
            session.add_all(
                StemModel(
                    separation_id=separation_id,
                    type=name,
                    file_path=paths.file_path,
                    stream_path=paths.stream_path,
                )
                for name, paths in stems.items()
            )
            self._finish(session, separation_id, "completed")

    def fail(self, separation_id: UUID, message: str) -> None:
        with self._session_factory.begin() as session:
            self._finish(session, separation_id, "failed", message)

    @staticmethod
    def _finish(
        session: Session, separation_id: UUID, status: str, message: str | None = None
    ) -> None:
        session.execute(
            update(SeparationModel)
            .where(SeparationModel.id == separation_id)
            .values(status=status, error_message=message, finished_at=func.now())
        )
