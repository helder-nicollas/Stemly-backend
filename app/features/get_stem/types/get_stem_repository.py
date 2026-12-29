from abc import ABC, abstractmethod
from uuid import UUID

from app.features.get_stem.types.stem import Stem


class GetStemRepository(ABC):
    @abstractmethod
    def find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem | None: ...
