from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import BinaryIO
from uuid import UUID

import boto3
from boto3.exceptions import Boto3Error
from botocore.client import BaseClient
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from app.config import S3Settings

# O navegador só precisa do link para começar a baixar. Depois disso, ele pode vencer.
LINK_SECONDS = 5 * 60
MEDIA_TYPES = {".mp3": "audio/mpeg", ".wav": "audio/wav", ".flac": "audio/flac"}


class StorageUnavailableError(OSError):
    """O armazenamento não respondeu ou recusou o pedido."""


@contextmanager
def _translate_errors() -> Iterator[None]:
    """Troca os erros do boto3 pelos de arquivo, iguais aos do disco."""
    try:
        yield
    except ClientError as error:
        if error.response["Error"]["Code"] in {"404", "NoSuchKey"}:
            raise FileNotFoundError(str(error)) from error
        raise StorageUnavailableError(str(error)) from error
    except (BotoCoreError, Boto3Error) as error:
        raise StorageUnavailableError(str(error)) from error


class S3MusicStorage:
    """Guarda os áudios em um bucket S3, como o MinIO ou o Cloudflare R2."""

    def __init__(self, settings: S3Settings) -> None:
        self._bucket = settings.bucket
        self._client = self._connect(settings, settings.endpoint_url)
        # A assinatura do link inclui o endereço, então não dá para trocá-lo depois.
        self._link_client = (
            self._connect(settings, settings.public_url)
            if settings.public_url
            else self._client
        )

    @staticmethod
    def _connect(settings: S3Settings, endpoint_url: str) -> BaseClient:
        return boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            region_name=settings.region,
            aws_access_key_id=settings.access_key,
            aws_secret_access_key=settings.secret_key,
            config=Config(
                signature_version="s3v4",
                s3={"addressing_style": "path"},
                connect_timeout=5,
                retries={"mode": "standard", "max_attempts": 3},
                # Nem todo serviço compatível com S3 aceita a soma de verificação extra.
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        )

    def create_bucket(self) -> None:
        """Pode rodar de novo: se o bucket já existe, não faz nada."""
        with _translate_errors():
            try:
                self._client.create_bucket(Bucket=self._bucket)
            except self._client.exceptions.BucketAlreadyOwnedByYou:
                pass

    def save_original(self, music_id: UUID, content: BinaryIO, extension: str) -> str:
        return self._upload(content, f"{music_id}/original{extension}")

    def save_stem(self, music_id: UUID, separation_id: UUID, source: Path) -> str:
        with source.open("rb") as content:
            return self._upload(content, f"{music_id}/{separation_id}/{source.name}")

    def import_file(self, source: Path, file_path: str) -> None:
        """Guarda um arquivo que já tem caminho, como os da pasta storage/."""
        with source.open("rb") as content:
            self._upload(content, file_path)

    @contextmanager
    def local_copy(self, file_path: str) -> Iterator[Path]:
        """Baixa para uma pasta temporária, apagada ao sair do with."""
        with TemporaryDirectory(prefix="stemly-") as folder:
            path = Path(folder) / Path(file_path).name
            with _translate_errors():
                self._client.download_file(self._bucket, file_path, str(path))
            yield path

    def locate(self, file_path: str) -> str:
        """Uma presigned URL. Quem tiver o link baixa o arquivo até ele vencer."""
        return self._link_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self._bucket, "Key": file_path},
            ExpiresIn=LINK_SECONDS,
        )

    def music_size(self, music_id: UUID) -> int:
        """Soma, em bytes, o original e as faixas."""
        with _translate_errors():
            return sum(item["Size"] for item in self._list(f"{music_id}/"))

    def delete_music(self, music_id: UUID) -> None:
        self._delete(f"{music_id}/")

    def delete_stems(self, music_id: UUID, separation_id: UUID) -> None:
        self._delete(f"{music_id}/{separation_id}/")

    def _upload(self, content: BinaryIO, key: str) -> str:
        with _translate_errors():
            self._client.upload_fileobj(
                content,
                self._bucket,
                key,
                ExtraArgs={"ContentType": MEDIA_TYPES[Path(key).suffix]},
            )
        return key

    def _list(self, prefix: str) -> Iterator[dict]:
        pages = self._client.get_paginator("list_objects_v2").paginate(
            Bucket=self._bucket, Prefix=prefix
        )
        for page in pages:
            yield from page.get("Contents", [])

    def _delete(self, prefix: str) -> None:
        # Uma música tem 9 arquivos, então apagar um por um é rápido o bastante.
        with _translate_errors():
            for item in list(self._list(prefix)):
                self._client.delete_object(Bucket=self._bucket, Key=item["Key"])
