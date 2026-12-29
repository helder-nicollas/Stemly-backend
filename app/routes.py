from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, UploadFile, status
from redis import Redis

from app.access_token_cookie import AccessTokenCookie
from app.config import Settings
from app.current_user import CurrentUserId, token_service
from app.database.session import SessionFactory
from app.email_tokens import SqlEmailTokens
from app.features.change_time_signature.change_time_signature_controller import (
    ChangeTimeSignatureController,
    ChangeTimeSignatureRequest,
    ChangeTimeSignatureResponse,
)
from app.features.change_time_signature.change_time_signature_repository import (
    SqlChangeTimeSignatureRepository,
)
from app.features.change_time_signature.change_time_signature_use_case import (
    ChangeTimeSignatureUseCase,
)
from app.features.confirm_email.confirm_email_controller import (
    CheckConfirmationLinkRequest,
    CheckConfirmationLinkResponse,
    ConfirmEmailController,
    ConfirmEmailRequest,
)
from app.features.confirm_email.confirm_email_repository import (
    SqlConfirmEmailRepository,
)
from app.features.confirm_email.confirm_email_use_case import ConfirmEmailUseCase
from app.features.delete_account.delete_account_controller import (
    DeleteAccountController,
    DeleteAccountRequest,
)
from app.features.delete_account.delete_account_repository import (
    SqlDeleteAccountRepository,
)
from app.features.delete_account.delete_account_use_case import DeleteAccountUseCase
from app.features.delete_music.delete_music_controller import DeleteMusicController
from app.features.delete_music.delete_music_repository import SqlDeleteMusicRepository
from app.features.delete_music.delete_music_use_case import DeleteMusicUseCase
from app.features.download_mix.download_mix_controller import (
    DownloadMixController,
    DownloadMixRequest,
)
from app.features.download_mix.download_mix_repository import SqlDownloadMixRepository
from app.features.download_mix.download_mix_use_case import DownloadMixUseCase
from app.features.download_mix.lame_stem_mixer import LameStemMixer
from app.features.get_account_usage.get_account_usage_controller import (
    GetAccountUsageController,
    GetAccountUsageResponse,
)
from app.features.get_account_usage.get_account_usage_repository import (
    SqlGetAccountUsageRepository,
)
from app.features.get_account_usage.get_account_usage_use_case import (
    GetAccountUsageUseCase,
)
from app.features.get_music.get_music_controller import (
    GetMusicController,
    GetMusicResponse,
)
from app.features.get_music.get_music_repository import SqlGetMusicRepository
from app.features.get_music.get_music_use_case import GetMusicUseCase
from app.features.get_profile.get_profile_controller import (
    GetProfileController,
    GetProfileResponse,
)
from app.features.get_profile.get_profile_repository import SqlGetProfileRepository
from app.features.get_profile.get_profile_use_case import GetProfileUseCase
from app.features.get_separation.get_separation_controller import (
    GetSeparationController,
    GetSeparationResponse,
)
from app.features.get_separation.get_separation_repository import (
    SqlGetSeparationRepository,
)
from app.features.get_separation.get_separation_use_case import GetSeparationUseCase
from app.features.get_stem.get_stem_controller import GetStemController
from app.features.get_stem.get_stem_repository import SqlGetStemRepository
from app.features.get_stem.get_stem_use_case import GetStemUseCase
from app.features.get_stem.soundfile_wav_converter import SoundFileWavConverter
from app.features.list_musics.list_musics_controller import (
    ListMusicsController,
    MusicSummaryResponse,
)
from app.features.list_musics.list_musics_repository import SqlListMusicsRepository
from app.features.list_musics.list_musics_use_case import ListMusicsUseCase
from app.features.login_user.login_user_controller import (
    LoginUserController,
    LoginUserRequest,
)
from app.features.login_user.login_user_repository import SqlLoginUserRepository
from app.features.login_user.login_user_use_case import LoginUserUseCase
from app.features.register_user.register_user_controller import (
    RegisterUserController,
    RegisterUserRequest,
    RegisterUserResponse,
)
from app.features.register_user.register_user_repository import (
    SqlRegisterUserRepository,
)
from app.features.register_user.register_user_use_case import RegisterUserUseCase
from app.features.request_confirmation.celery_confirmation_email_queue import (
    CeleryConfirmationEmailQueue,
)
from app.features.request_confirmation.request_confirmation_controller import (
    RequestConfirmationController,
    RequestConfirmationRequest,
)
from app.features.request_confirmation.request_confirmation_repository import (
    SqlPendingUsers,
)
from app.features.request_confirmation.request_confirmation_use_case import (
    LINK_LIFETIME,
    LINK_PURPOSE,
    RequestConfirmationUseCase,
)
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
from app.features.update_profile.update_profile_controller import (
    UpdateProfileController,
    UpdateProfileRequest,
)
from app.features.update_profile.update_profile_repository import (
    SqlUpdateProfileRepository,
)
from app.features.update_profile.update_profile_use_case import UpdateProfileUseCase
from app.music_storage import get_music_storage
from app.password_attempts import RedisPasswordAttempts
from app.security import Argon2PasswordHasher

router = APIRouter()

password_hasher = Argon2PasswordHasher()
password_attempts = RedisPasswordAttempts(
    Redis.from_url(Settings().redis_url, socket_connect_timeout=2, socket_timeout=2)
)
access_token_cookie = AccessTokenCookie(secure=Settings().cookie_secure)


def get_separate_music_controller() -> SeparateMusicController:
    return SeparateMusicController(
        SeparateMusicUseCase(
            repository=SqlSeparateMusicRepository(SessionFactory),
            storage=get_music_storage(),
            inspector=SphnAudioInspector(),
            queue=CelerySeparationQueue(),
        )
    )


def get_get_separation_controller() -> GetSeparationController:
    return GetSeparationController(
        GetSeparationUseCase(SqlGetSeparationRepository(SessionFactory))
    )


def get_get_stem_controller() -> GetStemController:
    return GetStemController(
        GetStemUseCase(
            repository=SqlGetStemRepository(SessionFactory),
            storage=get_music_storage(),
            converter=SoundFileWavConverter(),
        )
    )


def get_download_mix_controller() -> DownloadMixController:
    return DownloadMixController(
        DownloadMixUseCase(
            repository=SqlDownloadMixRepository(SessionFactory),
            storage=get_music_storage(),
            mixer=LameStemMixer(),
        )
    )


def build_request_confirmation() -> RequestConfirmationUseCase:
    return RequestConfirmationUseCase(
        users=SqlPendingUsers(SessionFactory),
        tokens=SqlEmailTokens(SessionFactory, LINK_PURPOSE, LINK_LIFETIME),
        queue=CeleryConfirmationEmailQueue(),
    )


def get_register_user_controller() -> RegisterUserController:
    return RegisterUserController(
        RegisterUserUseCase(
            repository=SqlRegisterUserRepository(SessionFactory),
            hasher=password_hasher,
            confirmation_email=build_request_confirmation(),
        )
    )


def get_request_confirmation_controller() -> RequestConfirmationController:
    return RequestConfirmationController(build_request_confirmation())


def get_confirm_email_controller() -> ConfirmEmailController:
    return ConfirmEmailController(
        ConfirmEmailUseCase(
            repository=SqlConfirmEmailRepository(SessionFactory),
            verifier=password_hasher,
            tokens=token_service,
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )


def get_login_user_controller() -> LoginUserController:
    return LoginUserController(
        LoginUserUseCase(
            repository=SqlLoginUserRepository(SessionFactory),
            verifier=password_hasher,
            tokens=token_service,
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )


def get_get_profile_controller() -> GetProfileController:
    return GetProfileController(
        GetProfileUseCase(SqlGetProfileRepository(SessionFactory))
    )


def get_update_profile_controller() -> UpdateProfileController:
    return UpdateProfileController(
        UpdateProfileUseCase(SqlUpdateProfileRepository(SessionFactory))
    )


def get_get_account_usage_controller() -> GetAccountUsageController:
    return GetAccountUsageController(
        GetAccountUsageUseCase(
            SqlGetAccountUsageRepository(SessionFactory), get_music_storage()
        )
    )


def get_delete_account_controller() -> DeleteAccountController:
    return DeleteAccountController(
        DeleteAccountUseCase(
            repository=SqlDeleteAccountRepository(SessionFactory),
            verifier=password_hasher,
            storage=get_music_storage(),
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )


def get_list_musics_controller() -> ListMusicsController:
    return ListMusicsController(
        ListMusicsUseCase(SqlListMusicsRepository(SessionFactory))
    )


def get_get_music_controller() -> GetMusicController:
    return GetMusicController(GetMusicUseCase(SqlGetMusicRepository(SessionFactory)))


def get_change_time_signature_controller() -> ChangeTimeSignatureController:
    return ChangeTimeSignatureController(
        ChangeTimeSignatureUseCase(SqlChangeTimeSignatureRepository(SessionFactory))
    )


def get_delete_music_controller() -> DeleteMusicController:
    return DeleteMusicController(
        DeleteMusicUseCase(
            SqlDeleteMusicRepository(SessionFactory), get_music_storage()
        )
    )


@router.post("/auth/register", status_code=status.HTTP_201_CREATED, tags=["auth"])
def register_user(
    body: RegisterUserRequest,
    controller: Annotated[
        RegisterUserController, Depends(get_register_user_controller)
    ],
) -> RegisterUserResponse:
    return controller.handle(body)


@router.post(
    "/auth/confirmation-email", status_code=status.HTTP_202_ACCEPTED, tags=["auth"]
)
def request_confirmation(
    body: RequestConfirmationRequest,
    controller: Annotated[
        RequestConfirmationController,
        Depends(get_request_confirmation_controller),
    ],
) -> None:
    controller.handle(body)


# POST, e não GET: o token vai no corpo, porque um endereço fica nos logs do servidor.
@router.post("/auth/confirm-email/check", tags=["auth"])
def check_confirmation_link(
    body: CheckConfirmationLinkRequest,
    controller: Annotated[
        ConfirmEmailController, Depends(get_confirm_email_controller)
    ],
) -> CheckConfirmationLinkResponse:
    return controller.check(body)


@router.post(
    "/auth/confirm-email", status_code=status.HTTP_204_NO_CONTENT, tags=["auth"]
)
def confirm_email(
    body: ConfirmEmailRequest,
    response: Response,
    controller: Annotated[
        ConfirmEmailController, Depends(get_confirm_email_controller)
    ],
) -> None:
    controller.confirm(body, response)


@router.post("/auth/login", status_code=status.HTTP_204_NO_CONTENT, tags=["auth"])
def login_user(
    body: LoginUserRequest,
    response: Response,
    controller: Annotated[LoginUserController, Depends(get_login_user_controller)],
) -> None:
    controller.login(body, response)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT, tags=["auth"])
def logout_user(
    response: Response,
    controller: Annotated[LoginUserController, Depends(get_login_user_controller)],
) -> None:
    controller.logout(response)


@router.get("/auth/me", tags=["auth"])
def get_profile(
    user_id: CurrentUserId,
    controller: Annotated[GetProfileController, Depends(get_get_profile_controller)],
) -> GetProfileResponse:
    return controller.handle(user_id)


@router.patch("/account", tags=["account"])
def update_profile(
    body: UpdateProfileRequest,
    user_id: CurrentUserId,
    controller: Annotated[
        UpdateProfileController, Depends(get_update_profile_controller)
    ],
) -> GetProfileResponse:
    return controller.handle(user_id, body)


@router.get("/account/usage", tags=["account"])
def get_account_usage(
    user_id: CurrentUserId,
    controller: Annotated[
        GetAccountUsageController, Depends(get_get_account_usage_controller)
    ],
) -> GetAccountUsageResponse:
    return controller.handle(user_id)


# POST, e não DELETE: a senha vai no corpo, que alguns proxies descartam em um DELETE.
@router.post(
    "/account/delete", status_code=status.HTTP_204_NO_CONTENT, tags=["account"]
)
def delete_account(
    body: DeleteAccountRequest,
    user_id: CurrentUserId,
    response: Response,
    controller: Annotated[
        DeleteAccountController, Depends(get_delete_account_controller)
    ],
) -> None:
    controller.handle(user_id, body, response)


@router.get("/musics", tags=["musics"])
def list_musics(
    user_id: CurrentUserId,
    controller: Annotated[ListMusicsController, Depends(get_list_musics_controller)],
) -> list[MusicSummaryResponse]:
    return controller.handle(user_id)


@router.get("/musics/{music_id}", tags=["musics"])
def get_music(
    music_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[GetMusicController, Depends(get_get_music_controller)],
) -> GetMusicResponse:
    return controller.handle(music_id, user_id)


@router.put("/musics/{music_id}/time-signature", tags=["musics"])
def change_time_signature(
    music_id: UUID,
    body: ChangeTimeSignatureRequest,
    user_id: CurrentUserId,
    controller: Annotated[
        ChangeTimeSignatureController, Depends(get_change_time_signature_controller)
    ],
) -> ChangeTimeSignatureResponse:
    return controller.handle(music_id, user_id, body)


@router.delete(
    "/musics/{music_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["musics"]
)
def delete_music(
    music_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[DeleteMusicController, Depends(get_delete_music_controller)],
) -> None:
    controller.handle(music_id, user_id)


@router.post("/musics/separate", status_code=status.HTTP_202_ACCEPTED, tags=["musics"])
def separate_music(
    file: UploadFile,
    user_id: CurrentUserId,
    controller: Annotated[
        SeparateMusicController, Depends(get_separate_music_controller)
    ],
) -> SeparateMusicResponse:
    return controller.handle(user_id, file)


@router.get("/separations/{separation_id}", tags=["separations"])
def get_separation(
    separation_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[
        GetSeparationController, Depends(get_get_separation_controller)
    ],
) -> GetSeparationResponse:
    return controller.handle(separation_id, user_id)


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
    separation_id: UUID,
    type: str,
    user_id: CurrentUserId,
    controller: Annotated[GetStemController, Depends(get_get_stem_controller)],
    download: bool = False,
) -> Response:
    return controller.handle(separation_id, type, user_id, download)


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
    controller: Annotated[DownloadMixController, Depends(get_download_mix_controller)],
) -> Response:
    return controller.handle(separation_id, user_id, volumes)
