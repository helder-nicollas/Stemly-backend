from abc import ABC, abstractmethod
from uuid import UUID

from app.features.get_separation.types.separation_details import SeparationDetails


class GetSeparationRepository(ABC):
    @abstractmethod
    def find(self, separation_id: UUID, user_id: UUID) -> SeparationDetails | None: ...
