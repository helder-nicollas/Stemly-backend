"""Copia os áudios de storage/ para o bucket. Não apaga nada, e pode rodar de novo."""

from filecmp import cmp
from pathlib import Path

from app.config.s3_settings import S3Settings
from app.services.music_storage.local_music_storage import STORAGE_DIR
from app.services.music_storage.s3_music_storage import MEDIA_TYPES, S3MusicStorage


def main() -> None:
    storage = S3MusicStorage(S3Settings())
    sources = [
        path for path in sorted(STORAGE_DIR.rglob("*")) if path.suffix in MEDIA_TYPES
    ]
    copied = 0
    for source in sources:
        file_path = source.relative_to(STORAGE_DIR).as_posix()
        if is_same(storage, file_path, source):
            continue
        storage.import_file(source, file_path)
        if not is_same(storage, file_path, source):
            raise SystemExit(f"A cópia ficou diferente do original: {file_path}")
        copied += 1
    print(f"{len(sources)} arquivos conferidos, {copied} copiados agora")


def is_same(storage: S3MusicStorage, file_path: str, source: Path) -> bool:
    """Baixa do bucket e compara byte a byte."""
    try:
        with storage.local_copy(file_path) as copy:
            return cmp(copy, source, shallow=False)
    except FileNotFoundError:
        return False


if __name__ == "__main__":
    main()
