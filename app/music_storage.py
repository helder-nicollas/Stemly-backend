import shutil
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
        return self._relative(path)

    def absolute(self, file_path: str) -> Path:
        return self._root / file_path

    def stems_dir(self, music_id: UUID, separation_id: UUID) -> Path:
        folder = self._root / str(music_id) / str(separation_id)
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def relative_stems(self, stems: dict[str, Path]) -> dict[str, str]:
        return {name: self._relative(path) for name, path in stems.items()}

    def delete_music(self, music_id: UUID) -> None:
        shutil.rmtree(self._root / str(music_id))

    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None:
        shutil.rmtree(
            self._root / str(music_id) / str(separation_id), ignore_errors=True
        )

    def _relative(self, path: Path) -> str:
        return path.relative_to(self._root).as_posix()
