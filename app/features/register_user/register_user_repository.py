from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import UserModel
from app.features.register_user.register_user_use_case import (
    EmailAlreadyUsedError,
    RegisteredUser,
)


class SqlRegisterUserRepository:
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def create(self, name: str, email: str, password_hash: str) -> RegisteredUser:
        # Quem garante o e-mail único é o banco. Consultar antes de inserir falharia
        # se dois cadastros iguais chegassem ao mesmo tempo.
        try:
            with self._session_factory.begin() as session:
                user = UserModel(name=name, email=email, password_hash=password_hash)
                session.add(user)
                session.flush()
                return RegisteredUser(id=user.id, name=user.name, email=user.email)
        except IntegrityError as error:
            raise EmailAlreadyUsedError from error
