from abc import ABC, abstractmethod
from uuid import UUID


class ConfirmationEmailQueue(ABC):
    @abstractmethod
    def publish(self, request_id: UUID) -> None: ...
