from abc import ABC, abstractmethod
from uuid import UUID


class EmailTokens(ABC):
    @abstractmethod
    def request(self, user_id: UUID) -> UUID | None: ...

    @abstractmethod
    def discard(self, request_id: UUID) -> None: ...
