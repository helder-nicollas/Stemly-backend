"""Cria o bucket dos áudios. Rode uma vez, depois de subir o MinIO."""

from app.config import S3Settings
from app.music_storage.s3_music_storage import S3MusicStorage


def main() -> None:
    settings = S3Settings()
    S3MusicStorage(settings).create_bucket()
    print(f"Bucket pronto: {settings.bucket}")


if __name__ == "__main__":
    main()
