from app.database.session import SessionFactory
from app.dependencies import access_token_cookie, password_attempts, password_hasher
from app.features.delete_account.delete_account_controller import (
    DeleteAccountController,
)
from app.features.delete_account.delete_account_repository import (
    SqlDeleteAccountRepository,
)
from app.features.delete_account.delete_account_use_case import DeleteAccountUseCase
from app.services.music_storage.get_music_storage import get_music_storage


def build_delete_account_controller() -> DeleteAccountController:
    return DeleteAccountController(
        DeleteAccountUseCase(
            repository=SqlDeleteAccountRepository(SessionFactory),
            verifier=password_hasher,
            storage=get_music_storage(),
            attempts=password_attempts,
        ),
        cookie=access_token_cookie,
    )
