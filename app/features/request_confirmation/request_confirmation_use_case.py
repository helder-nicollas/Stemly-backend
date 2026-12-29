from datetime import timedelta

from app.errors.queue_unavailable_error import QueueUnavailableError
from app.features.request_confirmation.types.confirmation_email import ConfirmationEmail
from app.features.request_confirmation.types.confirmation_email_queue import (
    ConfirmationEmailQueue,
)
from app.features.request_confirmation.types.pending_users import PendingUsers
from app.services.email_tokens.types.email_tokens import EmailTokens

LINK_PURPOSE = "confirm_email"

LINK_LIFETIME = timedelta(hours=24)


class RequestConfirmationUseCase(ConfirmationEmail):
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
