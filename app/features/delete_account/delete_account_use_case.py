import logging
from uuid import UUID

from app.features.delete_account.errors.account_processing_error import (
    AccountProcessingError,
)
from app.features.delete_account.errors.wrong_password_error import WrongPasswordError
from app.features.delete_account.types.delete_account_repository import (
    DeleteAccountRepository,
)
from app.services.music_storage.types.music_storage import MusicStorage
from app.services.password_attempts.types.password_attempts import PasswordAttempts
from app.utils.argon2_password_hasher import PasswordHasher

logger = logging.getLogger(__name__)


class DeleteAccountUseCase:
    def __init__(
        self,
        repository: DeleteAccountRepository,
        verifier: PasswordHasher,
        storage: MusicStorage,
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
