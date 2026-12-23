from uuid import UUID

from kombu.exceptions import OperationalError

from app.features.process_separation.process_separation_task import process_separation
from app.features.separate_music.separate_music_use_case import QueueUnavailableError


class CelerySeparationQueue:
    def publish(self, separation_id: UUID) -> None:
        try:
            process_separation.apply_async(args=[str(separation_id)], retry=False)
        except OperationalError as error:
            raise QueueUnavailableError from error
