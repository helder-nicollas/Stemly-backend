from uuid import UUID

from kombu.exceptions import OperationalError

from app.features.request_confirmation.send_confirmation_email_task import (
    send_confirmation_email,
)
from app.queue_errors import QueueUnavailableError


class CeleryConfirmationEmailQueue:
    def publish(self, request_id: UUID) -> None:
        try:
            send_confirmation_email.apply_async(args=[str(request_id)], retry=False)
        except OperationalError as error:
            raise QueueUnavailableError from error
