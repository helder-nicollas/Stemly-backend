from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.database.models.user_model import UserModel
from app.features.delete_account.types.delete_account_repository import (
    DeleteAccountRepository,
)


class SqlDeleteAccountRepository(DeleteAccountRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find_password_hash(self, user_id: UUID) -> str | None:
        with self._session_factory() as session:
            return session.scalar(
                select(UserModel.password_hash).where(UserModel.id == user_id)
            )

    def delete_unless_processing(self, user_id: UUID) -> list[UUID] | None:
        """Devolve as músicas apagadas, ou None se uma está sendo separada."""
        with self._session_factory.begin() as session:
            # Travar a conta impede que uma música nova entre durante a exclusão.
            session.execute(
                select(UserModel.id).where(UserModel.id == user_id).with_for_update()
            )
            music_ids = list(
                session.scalars(
                    select(MusicModel.id)
                    .where(MusicModel.user_id == user_id)
                    .with_for_update()
                )
            )
            # A trava impede o worker de começar entre esta consulta e o DELETE.
            statuses = session.scalars(
                select(SeparationModel.status)
                .where(SeparationModel.music_id.in_(music_ids))
                .with_for_update()
            ).all()
            if "processing" in statuses:
                return None

            # As separações e as faixas saem junto com as músicas, pelo ON DELETE
            # CASCADE. A conta não tem isso de propósito: apagar um usuário por engano
            # não pode levar as músicas.
            session.execute(delete(MusicModel).where(MusicModel.user_id == user_id))
            session.execute(delete(UserModel).where(UserModel.id == user_id))
            return music_ids
