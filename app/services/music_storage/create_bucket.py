"""Cria o bucket dos áudios. Rode uma vez, depois de subir o MinIO."""

from app.config.s3_settings import S3Settings
from app.services.music_storage.s3_music_storage import S3MusicStorage


def main() -> None:
    settings = S3Settings()
    S3MusicStorage(settings).create_bucket()
    print(f"Bucket pronto: {settings.bucket}")


if __name__ == "__main__":
    main()
