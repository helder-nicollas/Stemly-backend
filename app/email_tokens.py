import hashlib
import secrets
from datetime import timedelta
from uuid import UUID

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.database.models import EmailTokenModel, UserModel

COOLDOWN = timedelta(minutes=1)
MAX_PER_DAY = 5


def hash_token(token: str) -> str:
    # O token é aleatório e longo, impossível de adivinhar. Por isso basta o SHA-256,
    # sem um hash lento como o das senhas.
    return hashlib.sha256(token.encode()).hexdigest()


class SqlEmailTokens:
    """Os links de uso único enviados por e-mail.

    A API registra o pedido, e o worker cria o token na hora de enviar. Assim o token
    nunca passa pela fila, e o banco guarda só o hash dele.
    """

    def __init__(
        self, session_factory: sessionmaker[Session], purpose: str, lifetime: timedelta
    ) -> None:
        self._session_factory = session_factory
        self._purpose = purpose
        self._lifetime = lifetime

    def request(self, user_id: UUID) -> UUID | None:
        """Devolve o id do pedido, ou None se a pessoa passou do limite de envios."""
        with self._session_factory.begin() as session:
            # A trava impede dois pedidos juntos de passarem pelo limite.
            session.execute(
                select(UserModel.id).where(UserModel.id == user_id).with_for_update()
            )
            now = session.scalar(select(func.now()))
            sent_at = session.scalars(
                select(EmailTokenModel.created_at).where(
                    EmailTokenModel.user_id == user_id,
                    EmailTokenModel.purpose == self._purpose,
                    EmailTokenModel.created_at > now - timedelta(days=1),
                )
            ).all()
            if len(sent_at) >= MAX_PER_DAY:
                return None
            if sent_at and max(sent_at) > now - COOLDOWN:
                return None

            request = EmailTokenModel(
                user_id=user_id,
                purpose=self._purpose,
                created_at=now,
                expires_at=now + self._lifetime,
            )
            session.add(request)
            session.flush()
            return request.id

    def discard(self, request_id: UUID) -> None:
        """Apaga um pedido que não chegou à fila, para ele não contar no limite."""
        with self._session_factory.begin() as session:
            session.execute(
                delete(EmailTokenModel).where(EmailTokenModel.id == request_id)
            )

    def create_token(self, request_id: UUID) -> str | None:
        """Cria o token e cancela os anteriores. None se o pedido não vale mais."""
        with self._session_factory.begin() as session:
            request = session.get(EmailTokenModel, request_id)
            if request is None:
                return None
            newer = select(EmailTokenModel.id).where(
                EmailTokenModel.user_id == request.user_id,
                EmailTokenModel.purpose == request.purpose,
                EmailTokenModel.created_at > request.created_at,
            )
            is_expired = session.scalar(select(func.now() >= request.expires_at))
            # Uma nova tentativa atrasada não pode cancelar um link mais novo.
            if is_expired or session.scalar(newer.limit(1)) is not None:
                return None

            session.execute(
                update(EmailTokenModel)
                .where(
                    EmailTokenModel.user_id == request.user_id,
                    EmailTokenModel.purpose == request.purpose,
                    EmailTokenModel.id != request.id,
                    EmailTokenModel.expires_at > func.now(),
                )
                .values(expires_at=func.now())
            )
            token = secrets.token_urlsafe(32)
            request.token_hash = hash_token(token)
            return token
