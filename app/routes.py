from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, UploadFile, status

from app.features.change_time_signature.build_change_time_signature_controller import (
    build_change_time_signature_controller,
)
from app.features.change_time_signature.change_time_signature_controller import (
    ChangeTimeSignatureController,
)
from app.features.change_time_signature.change_time_signature_request import (
    ChangeTimeSignatureRequest,
)
from app.features.change_time_signature.change_time_signature_response import (
    ChangeTimeSignatureResponse,
)
from app.features.confirm_email.build_confirm_email_controller import (
    build_confirm_email_controller,
)
from app.features.confirm_email.check_confirmation_link_request import (
    CheckConfirmationLinkRequest,
)
from app.features.confirm_email.check_confirmation_link_response import (
    CheckConfirmationLinkResponse,
)
from app.features.confirm_email.confirm_email_controller import ConfirmEmailController
from app.features.confirm_email.confirm_email_request import ConfirmEmailRequest
from app.features.delete_account.build_delete_account_controller import (
    build_delete_account_controller,
)
from app.features.delete_account.delete_account_controller import (
    DeleteAccountController,
)
from app.features.delete_account.delete_account_request import DeleteAccountRequest
from app.features.delete_music.build_delete_music_controller import (
    build_delete_music_controller,
)
from app.features.delete_music.delete_music_controller import DeleteMusicController
from app.features.download_mix.build_download_mix_controller import (
    build_download_mix_controller,
)
from app.features.download_mix.download_mix_controller import DownloadMixController
from app.features.download_mix.download_mix_request import DownloadMixRequest
from app.features.get_account_usage.build_get_account_usage_controller import (
    build_get_account_usage_controller,
)
from app.features.get_account_usage.get_account_usage_controller import (
    GetAccountUsageController,
)
from app.features.get_account_usage.get_account_usage_response import (
    GetAccountUsageResponse,
)
from app.features.get_music.build_get_music_controller import build_get_music_controller
from app.features.get_music.get_music_controller import GetMusicController
from app.features.get_music.get_music_response import GetMusicResponse
from app.features.get_profile.build_get_profile_controller import (
    build_get_profile_controller,
)
from app.features.get_profile.get_profile_controller import GetProfileController
from app.features.get_profile.get_profile_response import GetProfileResponse
from app.features.get_separation.build_get_separation_controller import (
    build_get_separation_controller,
)
from app.features.get_separation.get_separation_controller import (
    GetSeparationController,
)
from app.features.get_separation.get_separation_response import GetSeparationResponse
from app.features.get_stem.build_get_stem_controller import build_get_stem_controller
from app.features.get_stem.get_stem_controller import GetStemController
from app.features.list_musics.build_list_musics_controller import (
    build_list_musics_controller,
)
from app.features.list_musics.list_musics_controller import ListMusicsController
from app.features.list_musics.music_summary_response import MusicSummaryResponse
from app.features.login_user.build_login_user_controller import (
    build_login_user_controller,
)
from app.features.login_user.login_user_controller import LoginUserController
from app.features.login_user.login_user_request import LoginUserRequest
from app.features.register_user.build_register_user_controller import (
    build_register_user_controller,
)
from app.features.register_user.register_user_controller import RegisterUserController
from app.features.register_user.register_user_request import RegisterUserRequest
from app.features.register_user.register_user_response import RegisterUserResponse
from app.features.request_confirmation.build_request_confirmation_controller import (
    build_request_confirmation_controller,
)
from app.features.request_confirmation.request_confirmation_controller import (
    RequestConfirmationController,
)
from app.features.request_confirmation.request_confirmation_request import (
    RequestConfirmationRequest,
)
from app.features.separate_music.build_separate_music_controller import (
    build_separate_music_controller,
)
from app.features.separate_music.separate_music_controller import (
    SeparateMusicController,
)
from app.features.separate_music.separate_music_response import SeparateMusicResponse
from app.features.update_profile.build_update_profile_controller import (
    build_update_profile_controller,
)
from app.features.update_profile.update_profile_controller import (
    UpdateProfileController,
)
from app.features.update_profile.update_profile_request import UpdateProfileRequest
from app.utils.get_current_user_id import CurrentUserId

router = APIRouter()


@router.post("/auth/register", status_code=status.HTTP_201_CREATED, tags=["auth"])
def register_user(
    body: RegisterUserRequest,
    controller: Annotated[
        RegisterUserController, Depends(build_register_user_controller)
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
        Depends(build_request_confirmation_controller),
    ],
) -> None:
    controller.handle(body)


# POST, e não GET: o token vai no corpo, porque um endereço fica nos logs do servidor.
@router.post("/auth/confirm-email/check", tags=["auth"])
def check_confirmation_link(
    body: CheckConfirmationLinkRequest,
    controller: Annotated[
        ConfirmEmailController, Depends(build_confirm_email_controller)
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
        ConfirmEmailController, Depends(build_confirm_email_controller)
    ],
) -> None:
    controller.confirm(body, response)


@router.post("/auth/login", status_code=status.HTTP_204_NO_CONTENT, tags=["auth"])
def login_user(
    body: LoginUserRequest,
    response: Response,
    controller: Annotated[LoginUserController, Depends(build_login_user_controller)],
) -> None:
    controller.login(body, response)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT, tags=["auth"])
def logout_user(
    response: Response,
    controller: Annotated[LoginUserController, Depends(build_login_user_controller)],
) -> None:
    controller.logout(response)


@router.get("/auth/me", tags=["auth"])
def get_profile(
    user_id: CurrentUserId,
    controller: Annotated[GetProfileController, Depends(build_get_profile_controller)],
) -> GetProfileResponse:
    return controller.handle(user_id)


@router.patch("/account", tags=["account"])
def update_profile(
    body: UpdateProfileRequest,
    user_id: CurrentUserId,
    controller: Annotated[
        UpdateProfileController, Depends(build_update_profile_controller)
    ],
) -> GetProfileResponse:
    return controller.handle(user_id, body)


@router.get("/account/usage", tags=["account"])
def get_account_usage(
    user_id: CurrentUserId,
    controller: Annotated[
        GetAccountUsageController, Depends(build_get_account_usage_controller)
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
        DeleteAccountController, Depends(build_delete_account_controller)
    ],
) -> None:
    controller.handle(user_id, body, response)


@router.get("/musics", tags=["musics"])
def list_musics(
    user_id: CurrentUserId,
    controller: Annotated[ListMusicsController, Depends(build_list_musics_controller)],
) -> list[MusicSummaryResponse]:
    return controller.handle(user_id)


@router.get("/musics/{music_id}", tags=["musics"])
def get_music(
    music_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[GetMusicController, Depends(build_get_music_controller)],
) -> GetMusicResponse:
    return controller.handle(music_id, user_id)


@router.put("/musics/{music_id}/time-signature", tags=["musics"])
def change_time_signature(
    music_id: UUID,
    body: ChangeTimeSignatureRequest,
    user_id: CurrentUserId,
    controller: Annotated[
        ChangeTimeSignatureController, Depends(build_change_time_signature_controller)
    ],
) -> ChangeTimeSignatureResponse:
    return controller.handle(music_id, user_id, body)


@router.delete(
    "/musics/{music_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["musics"]
)
def delete_music(
    music_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[
        DeleteMusicController, Depends(build_delete_music_controller)
    ],
) -> None:
    controller.handle(music_id, user_id)


@router.post("/musics/separate", status_code=status.HTTP_202_ACCEPTED, tags=["musics"])
def separate_music(
    file: UploadFile,
    user_id: CurrentUserId,
    controller: Annotated[
        SeparateMusicController, Depends(build_separate_music_controller)
    ],
) -> SeparateMusicResponse:
    return controller.handle(user_id, file)


@router.get("/separations/{separation_id}", tags=["separations"])
def get_separation(
    separation_id: UUID,
    user_id: CurrentUserId,
    controller: Annotated[
        GetSeparationController, Depends(build_get_separation_controller)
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
    controller: Annotated[GetStemController, Depends(build_get_stem_controller)],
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
    controller: Annotated[
        DownloadMixController, Depends(build_download_mix_controller)
    ],
) -> Response:
    return controller.handle(separation_id, user_id, volumes)
