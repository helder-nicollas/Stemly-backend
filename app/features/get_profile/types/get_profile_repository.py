from abc import ABC, abstractmethod
from uuid import UUID

from app.features.get_profile.types.profile import Profile


class GetProfileRepository(ABC):
    @abstractmethod
    def get(self, user_id: UUID) -> Profile: ...
