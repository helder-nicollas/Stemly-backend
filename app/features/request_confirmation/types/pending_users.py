from abc import ABC, abstractmethod
from uuid import UUID


class PendingUsers(ABC):
    @abstractmethod
    def find_id(self, email: str) -> UUID | None:
        """Devolve quem ainda não confirmou o e-mail."""
        ...
