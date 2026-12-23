from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, UploadFile, status

from app.current_user import get_current_user_id
from app.database.session import SessionFactory
from app.features.get_separation.get_separation_controller import (
    GetSeparationController,
    GetSeparationResponse,
)
from app.features.get_separation.get_separation_repository import (
    SqlGetSeparationRepository,
)
from app.features.get_separation.get_separation_use_case import GetSeparationUseCase
from app.features.separate_music.celery_separation_queue import (
    CelerySeparationQueue,
)
from app.features.separate_music.separate_music_controller import (
    SeparateMusicController,
    SeparateMusicResponse,
)
from app.features.separate_music.separate_music_repository import (
    SqlSeparateMusicRepository,
)
from app.features.separate_music.separate_music_use_case import SeparateMusicUseCase
from app.features.separate_music.sphn_audio_inspector import SphnAudioInspector
from app.music_storage import LocalMusicStorage

router = APIRouter()

CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]


def get_separate_music_controller() -> SeparateMusicController:
    return SeparateMusicController(
        SeparateMusicUseCase(
            repository=SqlSeparateMusicRepository(SessionFactory),
            storage=LocalMusicStorage(),
            inspector=SphnAudioInspector(),
            queue=CelerySeparationQueue(),
        )
    )


def get_get_separation_controller() -> GetSeparationController:
    return GetSeparationController(
        GetSeparationUseCase(SqlGetSeparationRepository(SessionFactory))
    )


@router.post("/musics/separate", status_code=status.HTTP_202_ACCEPTED)
def separate_music(
    file: UploadFile,
    user_id: CurrentUserId,
    controller: Annotated[
        SeparateMusicController, Depends(get_separate_music_controller)
    ],
) -> SeparateMusicResponse:
    return controller.handle(user_id, file)


@router.get("/separations/{separation_id}")
def get_separation(
    separation_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[
        GetSeparationController, Depends(get_get_separation_controller)
    ],
) -> GetSeparationResponse:
    return controller.handle(separation_id, user_id)
