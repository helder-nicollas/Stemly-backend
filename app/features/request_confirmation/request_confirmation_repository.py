from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import UserModel


class SqlPendingUsers:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find_id(self, email: str) -> UUID | None:
        with self._session_factory() as session:
            return session.scalar(
                select(UserModel.id).where(
                    UserModel.email == email, UserModel.email_confirmed_at.is_(None)
                )
            )
