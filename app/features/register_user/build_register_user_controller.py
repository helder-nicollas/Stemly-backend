from app.database.session import SessionFactory
from app.dependencies import password_hasher
from app.features.register_user.register_user_controller import RegisterUserController
from app.features.register_user.register_user_repository import (
    SqlRegisterUserRepository,
)
from app.features.register_user.register_user_use_case import RegisterUserUseCase
from app.features.request_confirmation.build_request_confirmation import (
    build_request_confirmation,
)


def build_register_user_controller() -> RegisterUserController:
    return RegisterUserController(
        RegisterUserUseCase(
            repository=SqlRegisterUserRepository(SessionFactory),
            hasher=password_hasher,
            confirmation_email=build_request_confirmation(),
        )
    )
