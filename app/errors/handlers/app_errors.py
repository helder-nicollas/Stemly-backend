from http import HTTPStatus

from app.errors.attempts_unavailable_error import AttemptsUnavailableError
from app.errors.invalid_token_error import InvalidTokenError
from app.errors.queue_unavailable_error import QueueUnavailableError
from app.errors.storage_unavailable_error import StorageUnavailableError
from app.errors.too_many_attempts_error import TooManyAttemptsError
from app.features.change_time_signature.errors.rhythm_not_analyzed_error import (
    RhythmNotAnalyzedError,
)
from app.features.confirm_email.errors.invalid_link_error import InvalidLinkError
from app.features.confirm_email.errors.wrong_confirmation_password_error import (
    WrongConfirmationPasswordError,
)
from app.features.delete_account.errors.account_processing_error import (
    AccountProcessingError,
)
from app.features.delete_account.errors.wrong_password_error import WrongPasswordError
from app.features.delete_music.errors.music_processing_error import MusicProcessingError
from app.features.download_mix.errors.silent_mix_error import SilentMixError
from app.features.get_music.errors.music_not_found_error import MusicNotFoundError
from app.features.get_separation.errors.separation_not_found_error import (
    SeparationNotFoundError,
)
from app.features.get_stem.errors.stem_not_found_error import StemNotFoundError
from app.features.login_user.errors.email_not_confirmed_error import (
    EmailNotConfirmedError,
)
from app.features.login_user.errors.invalid_credentials_error import (
    InvalidCredentialsError,
)
from app.features.register_user.errors.email_already_used_error import (
    EmailAlreadyUsedError,
)
from app.features.separate_music.errors.file_too_large_error import FileTooLargeError
from app.features.separate_music.errors.unreadable_audio_error import (
    UnreadableAudioError,
)
from app.features.separate_music.errors.unsupported_format_error import (
    UnsupportedFormatError,
)
from app.features.separate_music.separate_music_use_case import (
    ALLOWED_EXTENSIONS,
    MAX_SIZE_BYTES,
)
from app.services.password_attempts.redis_password_attempts import WINDOW

# Erro novo na aplicação? Basta acrescentar uma linha aqui.
APP_ERRORS: dict[type[Exception], tuple[HTTPStatus, str]] = {
    InvalidTokenError: (HTTPStatus.UNAUTHORIZED, "Faça login"),
    InvalidCredentialsError: (HTTPStatus.UNAUTHORIZED, "E-mail ou senha incorretos"),
    TooManyAttemptsError: (
        HTTPStatus.TOO_MANY_REQUESTS,
        f"Muitas tentativas. Espere {int(WINDOW.total_seconds() // 60)} minutos "
        "e tente de novo",
    ),
    AttemptsUnavailableError: (
        HTTPStatus.SERVICE_UNAVAILABLE,
        "Não foi possível conferir a senha. Tente de novo em instantes",
    ),
    EmailNotConfirmedError: (
        HTTPStatus.FORBIDDEN,
        "Confirme seu e-mail para entrar",
    ),
    InvalidLinkError: (HTTPStatus.GONE, "Este link venceu ou já foi usado"),
    WrongConfirmationPasswordError: (
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "Senha incorreta",
    ),
    MusicNotFoundError: (HTTPStatus.NOT_FOUND, "Música não encontrada"),
    MusicProcessingError: (
        HTTPStatus.CONFLICT,
        "Esta música está sendo separada. Espere terminar para apagar",
    ),
    WrongPasswordError: (HTTPStatus.UNPROCESSABLE_ENTITY, "Senha incorreta"),
    AccountProcessingError: (
        HTTPStatus.CONFLICT,
        "Uma música está sendo separada. Espere terminar para apagar a conta",
    ),
    RhythmNotAnalyzedError: (
        HTTPStatus.CONFLICT,
        "As batidas desta música ainda não foram analisadas",
    ),
    SeparationNotFoundError: (HTTPStatus.NOT_FOUND, "Separação não encontrada"),
    StemNotFoundError: (HTTPStatus.NOT_FOUND, "Faixa não encontrada"),
    SilentMixError: (
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "Deixe pelo menos uma faixa com som",
    ),
    EmailAlreadyUsedError: (HTTPStatus.CONFLICT, "Este e-mail já tem uma conta"),
    FileTooLargeError: (
        HTTPStatus.REQUEST_ENTITY_TOO_LARGE,
        f"O limite é de {MAX_SIZE_BYTES // (1024 * 1024)} MB",
    ),
    UnsupportedFormatError: (
        HTTPStatus.UNSUPPORTED_MEDIA_TYPE,
        f"Formatos aceitos: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
    ),
    UnreadableAudioError: (
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "Não foi possível ler o áudio",
    ),
    QueueUnavailableError: (
        HTTPStatus.SERVICE_UNAVAILABLE,
        "A fila está fora do ar. Tente de novo em instantes",
    ),
    StorageUnavailableError: (
        HTTPStatus.SERVICE_UNAVAILABLE,
        "O armazenamento dos áudios está fora do ar. Tente de novo em instantes",
    ),
}

# Erros que a tela mostra em um campo do formulário.
ERROR_FIELDS: dict[type[Exception], str] = {
    WrongPasswordError: "password",
    WrongConfirmationPasswordError: "password",
}
