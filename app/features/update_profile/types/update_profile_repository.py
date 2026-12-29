from abc import ABC, abstractmethod
from uuid import UUID

from app.features.get_profile.types.profile import Profile


class UpdateProfileRepository(ABC):
    @abstractmethod
    def rename(self, user_id: UUID, name: str) -> Profile: ...
