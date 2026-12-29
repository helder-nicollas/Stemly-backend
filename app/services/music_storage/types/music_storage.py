from abc import ABC, abstractmethod
from contextlib import AbstractContextManager
from pathlib import Path
from typing import BinaryIO
from uuid import UUID


class MusicStorage(ABC):
    """Onde ficam os áudios. O banco guarda só o caminho que save_* devolve."""

    @abstractmethod
    def save_original(
        self, music_id: UUID, content: BinaryIO, extension: str
    ) -> str: ...

    @abstractmethod
    def save_stem(self, music_id: UUID, separation_id: UUID, source: Path) -> str: ...

    @abstractmethod
    def local_copy(self, file_path: str) -> AbstractContextManager[Path]: ...

    @abstractmethod
    def locate(self, file_path: str) -> Path | str: ...

    @abstractmethod
    def music_size(self, music_id: UUID) -> int: ...

    @abstractmethod
    def delete_music(self, music_id: UUID) -> None: ...

    @abstractmethod
    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None: ...
