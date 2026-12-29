"""A conta de quem está logado."""

from fastapi import APIRouter, Response, status

from app.database.session import SessionFactory
from app.dependencies import access_token_cookie, password_attempts, password_hasher
from app.features.delete_account.delete_account_controller import (
    DeleteAccountController,
)
from app.features.delete_account.delete_account_repository import (
    SqlDeleteAccountRepository,
)
from app.features.delete_account.delete_account_request import DeleteAccountRequest
from app.features.delete_account.delete_account_use_case import DeleteAccountUseCase
from app.features.get_account_usage.get_account_usage_controller import (
    GetAccountUsageController,
)
from app.features.get_account_usage.get_account_usage_repository import (
    SqlGetAccountUsageRepository,
)
from app.features.get_account_usage.get_account_usage_response import (
    GetAccountUsageResponse,
)
from app.features.get_account_usage.get_account_usage_use_case import (
    GetAccountUsageUseCase,
)
from app.features.get_profile.get_profile_response import GetProfileResponse
from app.features.update_profile.update_profile_controller import (
    UpdateProfileController,
)
from app.features.update_profile.update_profile_repository import (
    SqlUpdateProfileRepository,
)
from app.features.update_profile.update_profile_request import UpdateProfileRequest
from app.features.update_profile.update_profile_use_case import UpdateProfileUseCase
from app.services.music_storage.get_music_storage import get_music_storage
from app.utils.get_current_user_id import CurrentUserId

router = APIRouter(tags=["account"])

update_profile_controller = UpdateProfileController(
    UpdateProfileUseCase(SqlUpdateProfileRepository(SessionFactory))
)


@router.patch("/account")
def update_profile(
    body: UpdateProfileRequest, user_id: CurrentUserId
) -> GetProfileResponse:
    return update_profile_controller.handle(user_id, body)


get_account_usage_controller = GetAccountUsageController(
    GetAccountUsageUseCase(
        SqlGetAccountUsageRepository(SessionFactory), get_music_storage()
    )
)


@router.get("/account/usage")
def get_account_usage(user_id: CurrentUserId) -> GetAccountUsageResponse:
    return get_account_usage_controller.handle(user_id)


delete_account_controller = DeleteAccountController(
    DeleteAccountUseCase(
        repository=SqlDeleteAccountRepository(SessionFactory),
        verifier=password_hasher,
        storage=get_music_storage(),
        attempts=password_attempts,
    ),
    cookie=access_token_cookie,
)


# POST, e não DELETE: a senha vai no corpo, que alguns proxies descartam em um DELETE.
@router.post("/account/delete", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(
    body: DeleteAccountRequest, user_id: CurrentUserId, response: Response
) -> None:
    delete_account_controller.handle(user_id, body, response)
