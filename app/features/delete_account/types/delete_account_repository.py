from abc import ABC, abstractmethod
from uuid import UUID


class DeleteAccountRepository(ABC):
    @abstractmethod
    def find_password_hash(self, user_id: UUID) -> str | None: ...

    @abstractmethod
    def delete_unless_processing(self, user_id: UUID) -> list[UUID] | None: ...
