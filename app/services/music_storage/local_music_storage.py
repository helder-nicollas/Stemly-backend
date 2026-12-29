import shutil
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from pathlib import Path
from typing import BinaryIO
from uuid import UUID

from app.services.music_storage.types.music_storage import MusicStorage

STORAGE_DIR = Path(__file__).resolve().parents[3] / "storage"


class LocalMusicStorage(MusicStorage):
    """Guarda os áudios em disco. O banco recebe só o caminho relativo à raiz."""

    def __init__(self, root: Path = STORAGE_DIR) -> None:
        self._root = root

    def save_original(self, music_id: UUID, content: BinaryIO, extension: str) -> str:
        path = self._root / str(music_id) / f"original{extension}"
        path.parent.mkdir(parents=True)
        with path.open("wb") as file:
            shutil.copyfileobj(content, file)
        return self._relative(path)

    def save_stem(self, music_id: UUID, separation_id: UUID, source: Path) -> str:
        path = self._root / str(music_id) / str(separation_id) / source.name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
        return self._relative(path)

    @contextmanager
    def local_copy(self, file_path: str) -> Iterator[Path]:
        """O arquivo já está neste computador, então não há o que copiar."""
        yield self._existing(file_path)

    def locate(self, file_path: str) -> Path:
        return self._existing(file_path)

    def music_size(self, music_id: UUID) -> int:
        """Soma, em bytes, o original e as faixas."""
        total = 0
        for path in (self._root / str(music_id)).rglob("*"):
            # Um arquivo pode ser apagado durante a conta.
            with suppress(FileNotFoundError):
                if path.is_file():
                    total += path.stat().st_size
        return total

    def delete_music(self, music_id: UUID) -> None:
        shutil.rmtree(self._root / str(music_id))

    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None:
        shutil.rmtree(
            self._root / str(music_id) / str(separation_id), ignore_errors=True
        )

    def _existing(self, file_path: str) -> Path:
        path = self._root / file_path
        if not path.is_file():
            raise FileNotFoundError(file_path)
        return path

    def _relative(self, path: Path) -> str:
        return path.relative_to(self._root).as_posix()
