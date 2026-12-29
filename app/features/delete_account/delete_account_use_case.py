import logging
from typing import Protocol
from uuid import UUID

logger = logging.getLogger(__name__)


class WrongPasswordError(Exception):
    """A senha digitada para confirmar não confere."""


class AccountProcessingError(Exception):
    """Uma música da conta está sendo separada agora."""


class DeleteAccountRepository(Protocol):
    def find_password_hash(self, user_id: UUID) -> str | None: ...

    def delete_unless_processing(self, user_id: UUID) -> list[UUID] | None: ...


class PasswordVerifier(Protocol):
    def verify(self, password: str, password_hash: str | None) -> bool: ...


class PasswordAttempts(Protocol):
    def register(self, account: str) -> None: ...

    def clear(self, account: str) -> None: ...


class MusicFiles(Protocol):
    def delete_music(self, music_id: UUID) -> None: ...


class DeleteAccountUseCase:
    def __init__(
        self,
        repository: DeleteAccountRepository,
        verifier: PasswordVerifier,
        storage: MusicFiles,
        attempts: PasswordAttempts,
    ) -> None:
        self._repository = repository
        self._verifier = verifier
        self._storage = storage
        self._attempts = attempts

    def execute(self, user_id: UUID, password: str) -> None:
        self._attempts.register(str(user_id))
        password_hash = self._repository.find_password_hash(user_id)
        if not self._verifier.verify(password, password_hash):
            raise WrongPasswordError
        self._attempts.clear(str(user_id))

        music_ids = self._repository.delete_unless_processing(user_id)
        if music_ids is None:
            raise AccountProcessingError

        # O banco vem primeiro: se os arquivos falharem, sobram pastas no disco, e não
        # uma conta pela metade.
        for music_id in music_ids:
            try:
                self._storage.delete_music(music_id)
            except OSError:
                logger.exception("Sobraram arquivos da música %s", music_id)
