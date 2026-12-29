from abc import ABC, abstractmethod
from uuid import UUID

from app.features.delete_music.types.delete_result import DeleteResult


class DeleteMusicRepository(ABC):
    @abstractmethod
    def delete_unless_processing(
        self, music_id: UUID, user_id: UUID
    ) -> DeleteResult: ...
