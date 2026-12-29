from abc import ABC, abstractmethod
from uuid import UUID

from app.features.download_mix.types.separated_music import SeparatedMusic


class DownloadMixRepository(ABC):
    @abstractmethod
    def find(self, separation_id: UUID, user_id: UUID) -> SeparatedMusic | None: ...
