from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.user_model import UserModel
from app.features.register_user.errors.email_already_used_error import (
    EmailAlreadyUsedError,
)
from app.features.register_user.types.register_user_repository import (
    RegisterUserRepository,
)
from app.features.register_user.types.registered_user import RegisteredUser


class SqlRegisterUserRepository(RegisterUserRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save_pending(self, name: str, email: str, password_hash: str) -> RegisteredUser:
        # Um só comando decide tudo. Consultar antes de gravar falharia se dois
        # cadastros iguais chegassem ao mesmo tempo.
        insert_user = insert(UserModel).values(
            name=name, email=email, password_hash=password_hash
        )
        # Substituir o cadastro que ninguém confirmou evita que uma pessoa prenda o
        # e-mail de outra.
        save_user = insert_user.on_conflict_do_update(
            index_elements=[UserModel.email],
            set_={"name": name, "password_hash": password_hash},
            where=UserModel.email_confirmed_at.is_(None),
        ).returning(UserModel.id)
        with self._session_factory.begin() as session:
            user_id = session.scalar(save_user)
        if user_id is None:
            raise EmailAlreadyUsedError
        return RegisteredUser(id=user_id, name=name, email=email)
