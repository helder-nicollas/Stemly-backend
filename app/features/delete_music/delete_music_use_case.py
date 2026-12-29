import logging
from uuid import UUID

from app.features.delete_music.errors.music_processing_error import MusicProcessingError
from app.features.delete_music.types.delete_music_repository import (
    DeleteMusicRepository,
)
from app.features.delete_music.types.delete_result import DeleteResult
from app.features.get_music.errors.music_not_found_error import MusicNotFoundError
from app.services.music_storage.types.music_storage import MusicStorage

logger = logging.getLogger(__name__)


class DeleteMusicUseCase:
    def __init__(
        self, repository: DeleteMusicRepository, storage: MusicStorage
    ) -> None:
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
