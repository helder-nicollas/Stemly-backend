from app.database.session import SessionFactory
from app.dependencies import (
    access_token_cookie,
    password_attempts,
    password_hasher,
    token_service,
)
from app.features.confirm_email.confirm_email_controller import ConfirmEmailController
from app.features.confirm_email.confirm_email_repository import (
    SqlConfirmEmailRepository,
)
from app.features.confirm_email.confirm_email_use_case import ConfirmEmailUseCase


def build_confirm_email_controller() -> ConfirmEmailController:
    return ConfirmEmailController(
        ConfirmEmailUseCase(
            repository=SqlConfirmEmailRepository(SessionFactory),
            verifier=password_hasher,
            tokens=token_service,
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )
