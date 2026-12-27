from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.database.models import UserModel
from app.features.get_profile.get_profile_use_case import Profile


class SqlUpdateProfileRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def rename(self, user_id: UUID, name: str) -> Profile:
        with self._session_factory.begin() as session:
            user = session.get_one(UserModel, user_id)
            user.name = name
            return Profile(
                id=user.id,
                name=user.name,
                email=user.email,
                created_at=user.created_at,
            )
