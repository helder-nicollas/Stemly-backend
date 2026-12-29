from collections.abc import Iterator
from contextlib import contextmanager

from boto3.exceptions import Boto3Error
from botocore.exceptions import BotoCoreError, ClientError

from app.errors.storage_unavailable_error import StorageUnavailableError


@contextmanager
def translate_storage_errors() -> Iterator[None]:
    """Troca os erros do boto3 pelos de arquivo, iguais aos do disco."""
    try:
        yield
    except ClientError as error:
        if error.response["Error"]["Code"] in {"404", "NoSuchKey"}:
            raise FileNotFoundError(str(error)) from error
        raise StorageUnavailableError(str(error)) from error
    except (BotoCoreError, Boto3Error) as error:
        raise StorageUnavailableError(str(error)) from error
