from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.database.models.user_model import UserModel
from app.features.get_profile.types.get_profile_repository import GetProfileRepository
from app.features.get_profile.types.profile import Profile


class SqlGetProfileRepository(GetProfileRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def get(self, user_id: UUID) -> Profile:
        with self._session_factory() as session:
            user = session.get_one(UserModel, user_id)
            return Profile(
                id=user.id,
                name=user.name,
                email=user.email,
                created_at=user.created_at,
            )
