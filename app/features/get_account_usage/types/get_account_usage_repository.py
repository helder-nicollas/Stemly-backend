from abc import ABC, abstractmethod
from uuid import UUID


class GetAccountUsageRepository(ABC):
    @abstractmethod
    def list_music_ids(self, user_id: UUID) -> list[UUID]: ...
