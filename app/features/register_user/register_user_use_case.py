from app.features.register_user.types.register_user_repository import (
    RegisterUserRepository,
)
from app.features.register_user.types.registered_user import RegisteredUser
from app.features.request_confirmation.types.confirmation_email import ConfirmationEmail
from app.utils.argon2_password_hasher import PasswordHasher


class RegisterUserUseCase:
    def __init__(
        self,
        repository: RegisterUserRepository,
        hasher: PasswordHasher,
        confirmation_email: ConfirmationEmail,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._confirmation_email = confirmation_email

    def execute(self, name: str, email: str, password: str) -> RegisteredUser:
        user = self._repository.save_pending(
            name=name,
            email=email.lower(),
            password_hash=self._hasher.hash(password),
        )
        self._confirmation_email.execute(user.email)
        return user
