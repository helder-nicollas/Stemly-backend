from datetime import timedelta
from typing import Protocol
from uuid import UUID

from app.queue_errors import QueueUnavailableError

LINK_PURPOSE = "confirm_email"
LINK_LIFETIME = timedelta(hours=24)


class PendingUsers(Protocol):
    def find_id(self, email: str) -> UUID | None:
        """Devolve quem ainda não confirmou o e-mail."""
        ...


class EmailTokens(Protocol):
    def request(self, user_id: UUID) -> UUID | None: ...

    def discard(self, request_id: UUID) -> None: ...


class ConfirmationEmailQueue(Protocol):
    def publish(self, request_id: UUID) -> None: ...


class RequestConfirmationUseCase:
    def __init__(
        self, users: PendingUsers, tokens: EmailTokens, queue: ConfirmationEmailQueue
    ) -> None:
        self._users = users
        self._tokens = tokens
        self._queue = queue

    def execute(self, email: str) -> None:
        """Não avisa se nada foi enviado, para não revelar quais e-mails têm conta."""
        user_id = self._users.find_id(email.lower())
        if user_id is None:
            return
        request_id = self._tokens.request(user_id)
        if request_id is None:
            return
        try:
            self._queue.publish(request_id)
        except QueueUnavailableError:
            self._tokens.discard(request_id)
            raise
