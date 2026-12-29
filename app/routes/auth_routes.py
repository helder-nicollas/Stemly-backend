"""Cadastro, confirmação do e-mail e login."""

from fastapi import APIRouter, Response, status

from app.database.session import SessionFactory
from app.dependencies import (
    access_token_cookie,
    password_attempts,
    password_hasher,
    token_service,
)
from app.features.confirm_email.check_confirmation_link_request import (
    CheckConfirmationLinkRequest,
)
from app.features.confirm_email.check_confirmation_link_response import (
    CheckConfirmationLinkResponse,
)
from app.features.confirm_email.confirm_email_controller import ConfirmEmailController
from app.features.confirm_email.confirm_email_repository import (
    SqlConfirmEmailRepository,
)
from app.features.confirm_email.confirm_email_request import ConfirmEmailRequest
from app.features.confirm_email.confirm_email_use_case import ConfirmEmailUseCase
from app.features.get_profile.get_profile_controller import GetProfileController
from app.features.get_profile.get_profile_repository import SqlGetProfileRepository
from app.features.get_profile.get_profile_response import GetProfileResponse
from app.features.get_profile.get_profile_use_case import GetProfileUseCase
from app.features.login_user.login_user_controller import LoginUserController
from app.features.login_user.login_user_repository import SqlLoginUserRepository
from app.features.login_user.login_user_request import LoginUserRequest
from app.features.login_user.login_user_use_case import LoginUserUseCase
from app.features.register_user.register_user_controller import RegisterUserController
from app.features.register_user.register_user_repository import (
    SqlRegisterUserRepository,
)
from app.features.register_user.register_user_request import RegisterUserRequest
from app.features.register_user.register_user_response import RegisterUserResponse
from app.features.register_user.register_user_use_case import RegisterUserUseCase
from app.features.request_confirmation.celery_confirmation_email_queue import (
    CeleryConfirmationEmailQueue,
)
from app.features.request_confirmation.request_confirmation_controller import (
    RequestConfirmationController,
)
from app.features.request_confirmation.request_confirmation_repository import (
    SqlPendingUsers,
)
from app.features.request_confirmation.request_confirmation_request import (
    RequestConfirmationRequest,
)
from app.features.request_confirmation.request_confirmation_use_case import (
    LINK_LIFETIME,
    LINK_PURPOSE,
    RequestConfirmationUseCase,
)
from app.services.email_tokens.sql_email_tokens import SqlEmailTokens
from app.utils.get_current_user_id import CurrentUserId

router = APIRouter(tags=["auth"])

request_confirmation_use_case = RequestConfirmationUseCase(
    users=SqlPendingUsers(SessionFactory),
    tokens=SqlEmailTokens(SessionFactory, LINK_PURPOSE, LINK_LIFETIME),
    queue=CeleryConfirmationEmailQueue(),
)
register_user_controller = RegisterUserController(
    RegisterUserUseCase(
        repository=SqlRegisterUserRepository(SessionFactory),
        hasher=password_hasher,
        confirmation_email=request_confirmation_use_case,
    )
)


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
def register_user(body: RegisterUserRequest) -> RegisterUserResponse:
    return register_user_controller.handle(body)


request_confirmation_controller = RequestConfirmationController(
    request_confirmation_use_case
)


@router.post("/auth/confirmation-email", status_code=status.HTTP_202_ACCEPTED)
def request_confirmation(body: RequestConfirmationRequest) -> None:
    request_confirmation_controller.handle(body)


confirm_email_controller = ConfirmEmailController(
    ConfirmEmailUseCase(
        repository=SqlConfirmEmailRepository(SessionFactory),
        verifier=password_hasher,
        tokens=token_service,
        attempts=password_attempts,
    ),
    cookie=access_token_cookie,
)


# POST, e não GET: o token vai no corpo, porque um endereço fica nos logs do servidor.
@router.post("/auth/confirm-email/check")
def check_confirmation_link(
    body: CheckConfirmationLinkRequest,
) -> CheckConfirmationLinkResponse:
    return confirm_email_controller.check(body)


@router.post("/auth/confirm-email", status_code=status.HTTP_204_NO_CONTENT)
def confirm_email(body: ConfirmEmailRequest, response: Response) -> None:
    confirm_email_controller.confirm(body, response)


login_user_controller = LoginUserController(
    LoginUserUseCase(
        repository=SqlLoginUserRepository(SessionFactory),
        verifier=password_hasher,
        tokens=token_service,
        attempts=password_attempts,
    ),
    cookie=access_token_cookie,
)


@router.post("/auth/login", status_code=status.HTTP_204_NO_CONTENT)
def login_user(body: LoginUserRequest, response: Response) -> None:
    login_user_controller.login(body, response)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout_user(response: Response) -> None:
    login_user_controller.logout(response)


get_profile_controller = GetProfileController(
    GetProfileUseCase(SqlGetProfileRepository(SessionFactory))
)


@router.get("/auth/me")
def get_profile(user_id: CurrentUserId) -> GetProfileResponse:
    return get_profile_controller.handle(user_id)
