from pathlib import Path
from typing import BinaryIO
from uuid import UUID, uuid4

from app.errors.queue_unavailable_error import QueueUnavailableError
from app.features.separate_music.errors.file_too_large_error import FileTooLargeError
from app.features.separate_music.errors.unreadable_audio_error import (
    UnreadableAudioError,
)
from app.features.separate_music.errors.unsupported_format_error import (
    UnsupportedFormatError,
)
from app.features.separate_music.types.audio_inspector import AudioInspector
from app.features.separate_music.types.new_music import NewMusic
from app.features.separate_music.types.queued_separation import QueuedSeparation
from app.features.separate_music.types.separate_music_repository import (
    SeparateMusicRepository,
)
from app.features.separate_music.types.separation_queue import SeparationQueue
from app.services.music_storage.types.music_storage import MusicStorage

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac"}

MAX_SIZE_BYTES = 50 * 1024 * 1024

MODEL = "htdemucs"


class SeparateMusicUseCase:
    """Guarda a música e publica o pedido na fila. Quem separa é o worker."""

    def __init__(
        self,
        repository: SeparateMusicRepository,
        storage: MusicStorage,
        inspector: AudioInspector,
        queue: SeparationQueue,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._inspector = inspector
        self._queue = queue

    def execute(
        self, user_id: UUID, filename: str, size: int, content: BinaryIO
    ) -> QueuedSeparation:
        extension = Path(filename).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            raise UnsupportedFormatError
        if size > MAX_SIZE_BYTES:
            raise FileTooLargeError

        duration = self._inspector.duration_seconds(content, extension)
        if not duration:
            raise UnreadableAudioError

        music_id = uuid4()
        file_path = self._storage.save_original(music_id, content, extension)
        try:
            separation = self._repository.create(
                NewMusic(
                    id=music_id,
                    user_id=user_id,
                    title=Path(filename).stem,
                    original_filename=filename,
                    file_path=file_path,
                    duration_seconds=duration,
                ),
                model=MODEL,
            )
            # Publica só depois de gravar: o worker precisa achar a linha no banco.
            try:
                self._queue.publish(separation.id)
            except QueueUnavailableError:
                self._repository.delete(separation)
                raise
            return separation
        except Exception:
            self._storage.delete_music(music_id)
            raise
