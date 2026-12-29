from abc import ABC, abstractmethod
from uuid import UUID

from app.features.get_music.types.music_details import MusicDetails


class GetMusicRepository(ABC):
    @abstractmethod
    def find(self, music_id: UUID, user_id: UUID) -> MusicDetails | None: ...
