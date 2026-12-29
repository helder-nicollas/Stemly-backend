from app.features.login_user.errors.email_not_confirmed_error import (
    EmailNotConfirmedError,
)
from app.features.login_user.errors.invalid_credentials_error import (
    InvalidCredentialsError,
)
from app.features.login_user.types.login_user_repository import LoginUserRepository
from app.services.jwt_token.types.token_issuer import TokenIssuer
from app.services.password_attempts.types.password_attempts import PasswordAttempts
from app.utils.argon2_password_hasher import PasswordHasher


class LoginUserUseCase:
    def __init__(
        self,
        repository: LoginUserRepository,
        verifier: PasswordHasher,
        tokens: TokenIssuer,
        attempts: PasswordAttempts,
    ) -> None:
        self._repository = repository
        self._verifier = verifier
        self._tokens = tokens
        self._attempts = attempts

    def execute(self, email: str, password: str) -> str:
        """Devolve o token de acesso."""
        email = email.lower()
        # Conta também os e-mails sem conta, para o limite não revelar quais têm.
        self._attempts.register(email)
        user = self._repository.find_by_email(email)
        password_hash = user.password_hash if user else None
        if not self._verifier.verify(password, password_hash) or user is None:
            raise InvalidCredentialsError
        self._attempts.clear(email)
        # Só depois da senha, para não revelar quem tem um cadastro pendente.
        if not user.is_confirmed:
            raise EmailNotConfirmedError
        return self._tokens.issue(user.id)
