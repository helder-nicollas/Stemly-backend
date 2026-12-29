from abc import ABC, abstractmethod
from uuid import UUID

from app.features.list_musics.types.music_summary import MusicSummary


class ListMusicsRepository(ABC):
    @abstractmethod
    def list_by_user(self, user_id: UUID) -> list[MusicSummary]: ...
