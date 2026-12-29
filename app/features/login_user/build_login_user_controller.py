from app.database.session import SessionFactory
from app.dependencies import (
    access_token_cookie,
    password_attempts,
    password_hasher,
    token_service,
)
from app.features.login_user.login_user_controller import LoginUserController
from app.features.login_user.login_user_repository import SqlLoginUserRepository
from app.features.login_user.login_user_use_case import LoginUserUseCase


def build_login_user_controller() -> LoginUserController:
    return LoginUserController(
        LoginUserUseCase(
            repository=SqlLoginUserRepository(SessionFactory),
            verifier=password_hasher,
            tokens=token_service,
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )
