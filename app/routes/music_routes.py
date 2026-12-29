"""As músicas, com as separações e as faixas de cada uma."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Response, UploadFile, status

from app.database.session import SessionFactory
from app.features.change_beats_per_bar.change_beats_per_bar_controller import (
    ChangeBeatsPerBarController,
)
from app.features.change_beats_per_bar.change_beats_per_bar_repository import (
    SqlChangeBeatsPerBarRepository,
)
from app.features.change_beats_per_bar.change_beats_per_bar_request import (
    ChangeBeatsPerBarRequest,
)
from app.features.change_beats_per_bar.change_beats_per_bar_response import (
    ChangeBeatsPerBarResponse,
)
from app.features.change_beats_per_bar.change_beats_per_bar_use_case import (
    ChangeBeatsPerBarUseCase,
)
from app.features.delete_music.delete_music_controller import DeleteMusicController
from app.features.delete_music.delete_music_repository import SqlDeleteMusicRepository
from app.features.delete_music.delete_music_use_case import DeleteMusicUseCase
from app.features.download_mix.download_mix_controller import DownloadMixController
from app.features.download_mix.download_mix_repository import SqlDownloadMixRepository
from app.features.download_mix.download_mix_request import DownloadMixRequest
from app.features.download_mix.download_mix_use_case import DownloadMixUseCase
from app.features.download_mix.lame_stem_mixer import LameStemMixer
from app.features.get_music.get_music_controller import GetMusicController
from app.features.get_music.get_music_repository import SqlGetMusicRepository
from app.features.get_music.get_music_response import GetMusicResponse
from app.features.get_music.get_music_use_case import GetMusicUseCase
from app.features.get_separation.get_separation_controller import (
    GetSeparationController,
)
from app.features.get_separation.get_separation_repository import (
    SqlGetSeparationRepository,
)
from app.features.get_separation.get_separation_response import GetSeparationResponse
from app.features.get_separation.get_separation_use_case import GetSeparationUseCase
from app.features.get_stem.get_stem_controller import GetStemController
from app.features.get_stem.get_stem_repository import SqlGetStemRepository
from app.features.get_stem.get_stem_use_case import GetStemUseCase
from app.features.get_stem.soundfile_wav_converter import SoundFileWavConverter
from app.features.list_musics.list_musics_controller import ListMusicsController
from app.features.list_musics.list_musics_repository import SqlListMusicsRepository
from app.features.list_musics.list_musics_use_case import ListMusicsUseCase
from app.features.list_musics.music_summary_response import MusicSummaryResponse
from app.features.separate_music.celery_separation_queue import CelerySeparationQueue
from app.features.separate_music.separate_music_controller import (
    SeparateMusicController,
)
from app.features.separate_music.separate_music_repository import (
    SqlSeparateMusicRepository,
)
from app.features.separate_music.separate_music_response import SeparateMusicResponse
from app.features.separate_music.separate_music_use_case import SeparateMusicUseCase
from app.features.separate_music.sphn_audio_inspector import SphnAudioInspector
from app.services.music_storage.get_music_storage import get_music_storage
from app.utils.get_current_user_id import CurrentUserId

router = APIRouter()

list_musics_controller = ListMusicsController(
    ListMusicsUseCase(SqlListMusicsRepository(SessionFactory))
)


@router.get("/musics", tags=["musics"])
def list_musics(user_id: CurrentUserId) -> list[MusicSummaryResponse]:
    return list_musics_controller.handle(user_id)


get_music_controller = GetMusicController(
    GetMusicUseCase(SqlGetMusicRepository(SessionFactory))
)


@router.get("/musics/{music_id}", tags=["musics"])
def get_music(music_id: UUID, user_id: CurrentUserId) -> GetMusicResponse:
    return get_music_controller.handle(music_id, user_id)


change_beats_per_bar_controller = ChangeBeatsPerBarController(
    ChangeBeatsPerBarUseCase(SqlChangeBeatsPerBarRepository(SessionFactory))
)


@router.put("/musics/{music_id}/beats-per-bar", tags=["musics"])
def change_beats_per_bar(
    music_id: UUID, body: ChangeBeatsPerBarRequest, user_id: CurrentUserId
) -> ChangeBeatsPerBarResponse:
    return change_beats_per_bar_controller.handle(music_id, user_id, body)


delete_music_controller = DeleteMusicController(
    DeleteMusicUseCase(SqlDeleteMusicRepository(SessionFactory), get_music_storage())
)


@router.delete(
    "/musics/{music_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["musics"]
)
def delete_music(music_id: UUID, user_id: CurrentUserId) -> None:
    delete_music_controller.handle(music_id, user_id)


separate_music_controller = SeparateMusicController(
    SeparateMusicUseCase(
        repository=SqlSeparateMusicRepository(SessionFactory),
        storage=get_music_storage(),
        inspector=SphnAudioInspector(),
        queue=CelerySeparationQueue(),
    )
)


@router.post("/musics/separate", status_code=status.HTTP_202_ACCEPTED, tags=["musics"])
def separate_music(file: UploadFile, user_id: CurrentUserId) -> SeparateMusicResponse:
    return separate_music_controller.handle(user_id, file)


get_separation_controller = GetSeparationController(
    GetSeparationUseCase(SqlGetSeparationRepository(SessionFactory))
)


@router.get("/separations/{separation_id}", tags=["separations"])
def get_separation(
    separation_id: UUID, user_id: CurrentUserId
) -> GetSeparationResponse:
    return get_separation_controller.handle(separation_id, user_id)


get_stem_controller = GetStemController(
    GetStemUseCase(
        repository=SqlGetStemRepository(SessionFactory),
        storage=get_music_storage(),
        converter=SoundFileWavConverter(),
    )
)


@router.get(
    "/separations/{separation_id}/stems/{type}",
    response_class=Response,
    responses={
        200: {"content": {"audio/mpeg": {}, "audio/wav": {}}},
        307: {"description": "Leva para o link temporário do MP3 no bucket"},
    },
    tags=["separations"],
)
def get_stem(
    separation_id: UUID, type: str, user_id: CurrentUserId, download: bool = False
) -> Response:
    return get_stem_controller.handle(separation_id, type, user_id, download)


download_mix_controller = DownloadMixController(
    DownloadMixUseCase(
        repository=SqlDownloadMixRepository(SessionFactory),
        storage=get_music_storage(),
        mixer=LameStemMixer(),
    )
)


@router.get(
    "/separations/{separation_id}/mix",
    response_class=Response,
    responses={200: {"content": {"audio/mpeg": {}}}},
    tags=["separations"],
)
def download_mix(
    separation_id: UUID,
    volumes: Annotated[DownloadMixRequest, Query()],
    user_id: CurrentUserId,
) -> Response:
    return download_mix_controller.handle(separation_id, user_id, volumes)
