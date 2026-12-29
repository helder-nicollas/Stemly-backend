from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class EmailAlreadyUsedError(Exception):
    """Já existe uma conta confirmada com este e-mail."""


@dataclass(frozen=True)
class RegisteredUser:
    id: UUID
    name: str
    email: str


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...


class RegisterUserRepository(Protocol):
    def save_pending(self, name: str, email: str, password_hash: str) -> RegisteredUser:
        """Cria o cadastro ou substitui um que ainda não foi confirmado."""
        ...


class ConfirmationEmail(Protocol):
    def execute(self, email: str) -> None: ...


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
