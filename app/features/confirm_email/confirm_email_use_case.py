from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


class InvalidLinkError(Exception):
    """O link não existe, venceu, foi cancelado ou já foi usado."""


class WrongConfirmationPasswordError(Exception):
    """A senha não é a do cadastro."""


@dataclass(frozen=True)
class PendingConfirmation:
    user_id: UUID
    email: str
    password_hash: str


class PasswordVerifier(Protocol):
    def verify(self, password: str, password_hash: str | None) -> bool: ...


class PasswordAttempts(Protocol):
    def register(self, account: str) -> None: ...

    def clear(self, account: str) -> None: ...


class TokenIssuer(Protocol):
    def issue(self, user_id: UUID) -> str: ...


class ConfirmEmailRepository(Protocol):
    def find(self, token: str) -> PendingConfirmation | None: ...

    def confirm(self, token: str, confirmation: PendingConfirmation) -> bool: ...


class ConfirmEmailUseCase:
    def __init__(
        self,
        repository: ConfirmEmailRepository,
        verifier: PasswordVerifier,
        tokens: TokenIssuer,
        attempts: PasswordAttempts,
    ) -> None:
        self._repository = repository
        self._verifier = verifier
        self._tokens = tokens
        self._attempts = attempts

    def find_email(self, token: str) -> str:
        """Só consulta. Um leitor de e-mail que abre links sozinho não gasta o link."""
        return self._find(token).email

    def execute(self, token: str, password: str) -> str:
        """Confirma o cadastro e devolve o token de acesso.

        O link prova que o e-mail é da pessoa, e a senha prova que foi ela quem fez o
        cadastro. Sem a senha, o dono de um e-mail poderia liberar, sem perceber, a
        conta que outra pessoa abriu com ele.
        """
        confirmation = self._find(token)
        self._attempts.register(confirmation.email)
        if not self._verifier.verify(password, confirmation.password_hash):
            raise WrongConfirmationPasswordError
        self._attempts.clear(confirmation.email)
        if not self._repository.confirm(token, confirmation):
            raise InvalidLinkError
        return self._tokens.issue(confirmation.user_id)

    def _find(self, token: str) -> PendingConfirmation:
        confirmation = self._repository.find(token)
        if confirmation is None:
            raise InvalidLinkError
        return confirmation
