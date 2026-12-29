from sqlalchemy import func, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.database.models.email_token_model import EmailTokenModel
from app.database.models.user_model import UserModel
from app.features.confirm_email.types.confirm_email_repository import (
    ConfirmEmailRepository,
)
from app.features.confirm_email.types.pending_confirmation import PendingConfirmation
from app.features.request_confirmation.request_confirmation_use_case import LINK_PURPOSE
from app.utils.hash_token import hash_token


class SqlConfirmEmailRepository(ConfirmEmailRepository):
    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def find(self, token: str) -> PendingConfirmation | None:
        with self._session_factory() as session:
            user = session.scalar(
                select(UserModel)
                .join(EmailTokenModel)
                .where(
                    EmailTokenModel.token_hash == hash_token(token),
                    EmailTokenModel.purpose == LINK_PURPOSE,
                    EmailTokenModel.expires_at > func.now(),
                    UserModel.email_confirmed_at.is_(None),
                )
            )
            if user is None:
                return None
            return PendingConfirmation(user.id, user.email, user.password_hash)

    def confirm(self, token: str, confirmation: PendingConfirmation) -> bool:
        """Devolve False se o link ou o cadastro mudou desde a consulta."""
        with self._session_factory.begin() as session:
            used = session.execute(
                update(EmailTokenModel)
                .where(
                    EmailTokenModel.token_hash == hash_token(token),
                    EmailTokenModel.expires_at > func.now(),
                )
                .values(expires_at=func.now())
            )
            confirmed = session.execute(
                update(UserModel)
                .where(
                    UserModel.id == confirmation.user_id,
                    UserModel.email_confirmed_at.is_(None),
                    # Um cadastro refeito neste instante trocaria a senha conferida.
                    UserModel.password_hash == confirmation.password_hash,
                )
                .values(email_confirmed_at=func.now())
            )
            if used.rowcount == 1 and confirmed.rowcount == 1:
                return True
            session.rollback()
            return False
