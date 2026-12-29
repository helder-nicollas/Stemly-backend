from abc import ABC, abstractmethod
from uuid import UUID


class TokenIssuer(ABC):
    @abstractmethod
    def issue(self, user_id: UUID) -> str: ...
