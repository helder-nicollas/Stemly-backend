import logging
from enum import Enum, auto
from typing import Protocol
from uuid import UUID

from app.features.get_music.get_music_use_case import MusicNotFoundError

logger = logging.getLogger(__name__)


class MusicProcessingError(Exception):
    """A música está sendo separada agora."""


class DeleteResult(Enum):
    DELETED = auto()
    NOT_FOUND = auto()
    PROCESSING = auto()


class DeleteMusicRepository(Protocol):
    def delete_unless_processing(
        self, music_id: UUID, user_id: UUID
    ) -> DeleteResult: ...


class MusicFiles(Protocol):
    def delete_music(self, music_id: UUID) -> None: ...


class DeleteMusicUseCase:
    def __init__(self, repository: DeleteMusicRepository, storage: MusicFiles) -> None:
        self._repository = repository
        self._storage = storage

    def execute(self, music_id: UUID, user_id: UUID) -> None:
        result = self._repository.delete_unless_processing(music_id, user_id)
        if result is DeleteResult.NOT_FOUND:
            raise MusicNotFoundError
        if result is DeleteResult.PROCESSING:
            raise MusicProcessingError

        # O banco vem primeiro: se os arquivos falharem, sobra uma pasta no disco, e
        # não uma música que não toca na lista.
        try:
            self._storage.delete_music(music_id)
        except OSError:
            logger.exception("Sobraram arquivos da música %s", music_id)
