from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol
from uuid import UUID, uuid4

ALLOWED_EXTENSIONS = {".mp3", ".wav", ".flac"}
MAX_SIZE_BYTES = 100 * 1024 * 1024
MODEL = "htdemucs"


class UnsupportedFormatError(Exception):
    """A extensão do arquivo não é aceita."""


class FileTooLargeError(Exception):
    """O arquivo passa do tamanho máximo."""


class UnreadableAudioError(Exception):
    """O arquivo não contém um áudio que dê para ler."""


class QueueUnavailableError(Exception):
    """A fila está fora do ar."""


@dataclass(frozen=True)
class NewMusic:
    id: UUID
    user_id: UUID
    title: str
    original_filename: str
    file_path: str
    duration_seconds: float


@dataclass(frozen=True)
class QueuedSeparation:
    id: UUID
    music_id: UUID
    status: str


class AudioInspector(Protocol):
    def duration_seconds(self, path: Path) -> float | None: ...


class MusicStorage(Protocol):
    def save_original(
        self, music_id: UUID, content: BinaryIO, extension: str
    ) -> str: ...

    def absolute(self, file_path: str) -> Path: ...

    def delete_music(self, music_id: UUID) -> None: ...


class SeparateMusicRepository(Protocol):
    def create(self, music: NewMusic, model: str) -> QueuedSeparation: ...

    def delete(self, separation: QueuedSeparation) -> None: ...


class SeparationQueue(Protocol):
    def publish(self, separation_id: UUID) -> None: ...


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

        music_id = uuid4()
        file_path = self._storage.save_original(music_id, content, extension)
        try:
            duration = self._inspector.duration_seconds(
                self._storage.absolute(file_path)
            )
            if not duration:
                raise UnreadableAudioError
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
