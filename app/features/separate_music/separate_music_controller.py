from uuid import UUID

from fastapi import HTTPException, UploadFile, status
from pydantic import BaseModel

from app.features.separate_music.separate_music_use_case import (
    ALLOWED_EXTENSIONS,
    MAX_SIZE_BYTES,
    FileTooLargeError,
    QueueUnavailableError,
    SeparateMusicUseCase,
    UnreadableAudioError,
    UnsupportedFormatError,
)


class SeparateMusicResponse(BaseModel):
    separation_id: UUID
    music_id: UUID
    status: str


class SeparateMusicController:
    """Traduz HTTP para o caso de uso, e o resultado ou erro de volta para HTTP."""

    def __init__(self, use_case: SeparateMusicUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID, file: UploadFile) -> SeparateMusicResponse:
        try:
            separation = self._use_case.execute(
                user_id=user_id,
                filename=file.filename or "",
                size=file.size or 0,
                content=file.file,
            )
        except UnsupportedFormatError as error:
            allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
            raise HTTPException(
                status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, f"Formatos aceitos: {allowed}"
            ) from error
        except FileTooLargeError as error:
            limit = MAX_SIZE_BYTES // (1024 * 1024)
            raise HTTPException(413, f"O limite é de {limit} MB") from error
        except UnreadableAudioError as error:
            raise HTTPException(422, "Não foi possível ler o áudio") from error
        except QueueUnavailableError as error:
            raise HTTPException(
                status.HTTP_503_SERVICE_UNAVAILABLE,
                "A fila está fora do ar. Tente de novo em instantes",
            ) from error
        return SeparateMusicResponse(
            separation_id=separation.id,
            music_id=separation.music_id,
            status=separation.status,
        )
