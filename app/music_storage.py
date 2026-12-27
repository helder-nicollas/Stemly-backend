import shutil
from contextlib import suppress
from pathlib import Path
from typing import BinaryIO
from uuid import UUID

STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"


class LocalMusicStorage:
    """Guarda os áudios em disco. O banco recebe só o caminho relativo à raiz."""

    def __init__(self, root: Path = STORAGE_DIR) -> None:
        self._root = root

    def save_original(self, music_id: UUID, content: BinaryIO, extension: str) -> str:
        path = self._root / str(music_id) / f"original{extension}"
        path.parent.mkdir(parents=True)
        with path.open("wb") as file:
            shutil.copyfileobj(content, file)
        return self.relative(path)

    def absolute(self, file_path: str) -> Path:
        return self._root / file_path

    def stems_dir(self, music_id: UUID, separation_id: UUID) -> Path:
        folder = self._root / str(music_id) / str(separation_id)
        folder.mkdir(parents=True, exist_ok=True)
        return folder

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

    def relative(self, path: Path) -> str:
        return path.relative_to(self._root).as_posix()
