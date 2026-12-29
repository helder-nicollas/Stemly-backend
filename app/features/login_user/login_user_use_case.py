from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class InvalidCredentialsError(Exception):
    """E-mail ou senha não conferem."""


class EmailNotConfirmedError(Exception):
    """A senha está certa, mas falta clicar no link enviado por e-mail."""


@dataclass(frozen=True)
class UserCredentials:
    id: UUID
    password_hash: str
    is_confirmed: bool


class PasswordVerifier(Protocol):
    def verify(self, password: str, password_hash: str | None) -> bool: ...


class PasswordAttempts(Protocol):
    def register(self, account: str) -> None: ...

    def clear(self, account: str) -> None: ...


class TokenIssuer(Protocol):
    def issue(self, user_id: UUID) -> str: ...


class LoginUserRepository(Protocol):
    def find_by_email(self, email: str) -> UserCredentials | None: ...


class LoginUserUseCase:
    def __init__(
        self,
        repository: LoginUserRepository,
        verifier: PasswordVerifier,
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
