from app.features.confirm_email.errors.invalid_link_error import InvalidLinkError
from app.features.confirm_email.errors.wrong_confirmation_password_error import (
    WrongConfirmationPasswordError,
)
from app.features.confirm_email.types.confirm_email_repository import (
    ConfirmEmailRepository,
)
from app.features.confirm_email.types.pending_confirmation import PendingConfirmation
from app.services.jwt_token.types.token_issuer import TokenIssuer
from app.services.password_attempts.types.password_attempts import PasswordAttempts
from app.utils.argon2_password_hasher import PasswordHasher


class ConfirmEmailUseCase:
    def __init__(
        self,
        repository: ConfirmEmailRepository,
        verifier: PasswordHasher,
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
