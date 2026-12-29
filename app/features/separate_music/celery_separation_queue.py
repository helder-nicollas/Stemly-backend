from uuid import UUID

from kombu.exceptions import OperationalError

from app.errors.queue_unavailable_error import QueueUnavailableError
from app.features.process_separation.process_separation_task import process_separation
from app.features.separate_music.types.separation_queue import SeparationQueue


class CelerySeparationQueue(SeparationQueue):
    def publish(self, separation_id: UUID) -> None:
        try:
            process_separation.apply_async(args=[str(separation_id)], retry=False)
        except OperationalError as error:
            raise QueueUnavailableError from error
