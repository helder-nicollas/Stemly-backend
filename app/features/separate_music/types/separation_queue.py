from abc import ABC, abstractmethod
from uuid import UUID


class SeparationQueue(ABC):
    @abstractmethod
    def publish(self, separation_id: UUID) -> None: ...
