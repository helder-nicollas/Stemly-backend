from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import MusicModel, SeparationModel, StemModel
from app.features.download_mix.download_mix_use_case import SeparatedMusic


class SqlDownloadMixRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find(self, separation_id: UUID, user_id: UUID) -> SeparatedMusic | None:
        """Devolve None também quando a separação ainda não tem faixas."""
        with self._session_factory() as session:
            rows = session.execute(
                select(MusicModel.title, StemModel.type, StemModel.file_path)
                .join(SeparationModel, SeparationModel.music_id == MusicModel.id)
                .join(StemModel, StemModel.separation_id == SeparationModel.id)
                .where(
                    SeparationModel.id == separation_id,
                    MusicModel.user_id == user_id,
                )
            ).all()
            if not rows:
                return None
            return SeparatedMusic(
                title=rows[0].title,
                stem_paths={row.type: row.file_path for row in rows},
            )
