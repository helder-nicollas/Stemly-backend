from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class EmailAlreadyUsedError(Exception):
    """Já existe uma conta com este e-mail."""


@dataclass(frozen=True)
class RegisteredUser:
    id: UUID
    name: str
    email: str


class PasswordHasher(Protocol):
    def hash(self, password: str) -> str: ...


class RegisterUserRepository(Protocol):
    def create(self, name: str, email: str, password_hash: str) -> RegisteredUser: ...


class RegisterUserUseCase:
    def __init__(
        self, repository: RegisterUserRepository, hasher: PasswordHasher
    ) -> None:
        self._repository = repository
        self._hasher = hasher

    def execute(self, name: str, email: str, password: str) -> RegisteredUser:
        return self._repository.create(
            name=name,
            email=email.lower(),
            password_hash=self._hasher.hash(password),
        )
