from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import UserModel
from app.features.login_user.login_user_use_case import UserCredentials


class SqlLoginUserRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find_by_email(self, email: str) -> UserCredentials | None:
        with self._session_factory() as session:
            user = session.scalar(select(UserModel).where(UserModel.email == email))
            if user is None:
                return None
            return UserCredentials(
                id=user.id,
                password_hash=user.password_hash,
                is_confirmed=user.email_confirmed_at is not None,
            )
