from uuid import UUID

from kombu.exceptions import OperationalError

from app.errors.queue_unavailable_error import QueueUnavailableError
from app.features.request_confirmation.send_confirmation_email_task import (
    send_confirmation_email,
)
from app.features.request_confirmation.types.confirmation_email_queue import (
    ConfirmationEmailQueue,
)


class CeleryConfirmationEmailQueue(ConfirmationEmailQueue):
    def publish(self, request_id: UUID) -> None:
        try:
            send_confirmation_email.apply_async(args=[str(request_id)], retry=False)
        except OperationalError as error:
            raise QueueUnavailableError from error
