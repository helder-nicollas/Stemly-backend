from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

from app.features.change_time_signature.change_time_signature_use_case import (
    RhythmNotAnalyzedError,
)
from app.features.confirm_email.confirm_email_use_case import (
    InvalidLinkError,
    WrongConfirmationPasswordError,
)
from app.features.delete_account.delete_account_use_case import (
    AccountProcessingError,
    WrongPasswordError,
)
from app.features.delete_music.delete_music_use_case import MusicProcessingError
from app.features.download_mix.download_mix_use_case import SilentMixError
from app.features.get_music.get_music_use_case import MusicNotFoundError
from app.features.get_separation.get_separation_use_case import SeparationNotFoundError
from app.features.get_stem.get_stem_use_case import StemNotFoundError
from app.features.login_user.login_user_use_case import (
    EmailNotConfirmedError,
    InvalidCredentialsError,
)
from app.features.register_user.register_user_use_case import EmailAlreadyUsedError
from app.features.separate_music.separate_music_use_case import (
    ALLOWED_EXTENSIONS,
    MAX_SIZE_BYTES,
    FileTooLargeError,
    UnreadableAudioError,
    UnsupportedFormatError,
)
from app.music_storage.s3_music_storage import StorageUnavailableError
from app.password_attempts import (
    WINDOW,
    AttemptsUnavailableError,
    TooManyAttemptsError,
)
from app.queue_errors import QueueUnavailableError
from app.security import InvalidTokenError


class FieldError(BaseModel):
    field: str
    message: str


class ErrorResponse(BaseModel):
    """O corpo de todo erro da API. "errors" só vem nos erros de validação."""

    detail: str
    errors: list[FieldError] | None = None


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

FRAMEWORK_MESSAGES = {
    HTTPStatus.NOT_FOUND: "Rota não encontrada",
    HTTPStatus.METHOD_NOT_ALLOWED: "Método não permitido nesta rota",
}

VALIDATION_MESSAGES = {
    "missing": "Campo obrigatório",
    "string_too_short": "Use pelo menos {min_length} caractere(s)",
    "string_too_long": "Use no máximo {max_length} caracteres",
    "string_type": "Deve ser um texto",
    "uuid_parsing": "Id inválido",
    "float_parsing": "Deve ser um número",
    "greater_than_equal": "O mínimo é {ge:g}",
    "less_than_equal": "O máximo é {le:g}",
    "extra_forbidden": "Campo desconhecido",
    "json_invalid": "JSON inválido",
}


def error_response(
    status: int,
    detail: str,
    errors: list[FieldError] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(detail=detail, errors=errors)
    return JSONResponse(body.model_dump(exclude_none=True), status, headers)


def handle_app_error(_: Request, error: Exception) -> JSONResponse:
    status, detail = APP_ERRORS[type(error)]
    field = ERROR_FIELDS.get(type(error))
    errors = [FieldError(field=field, message=detail)] if field else None
    return error_response(status, detail, errors)


def handle_http_error(_: Request, error: HTTPException) -> JSONResponse:
    detail = FRAMEWORK_MESSAGES.get(error.status_code, error.detail)
    return error_response(error.status_code, detail, headers=error.headers)


def handle_validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
    # O valor enviado fica fora da resposta, porque pode ser uma senha.
    return error_response(
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "Dados inválidos",
        [to_field_error(item) for item in error.errors()],
    )


def to_field_error(item: dict) -> FieldError:
    # "loc" é o caminho até o campo, como ("body", "email").
    origin, *path = item["loc"]
    field = ".".join(str(part) for part in path)
    if item["type"] == "json_invalid" or not field:
        field = origin
    if item["type"] == "value_error" and field == "email":
        return FieldError(field=field, message="E-mail inválido")
    message = VALIDATION_MESSAGES.get(item["type"], "Valor inválido")
    return FieldError(field=field, message=message.format(**item.get("ctx", {})))


def handle_unexpected_error(_: Request, __: Exception) -> JSONResponse:
    # O servidor registra o erro completo no terminal; o cliente não vê detalhes.
    return error_response(
        HTTPStatus.INTERNAL_SERVER_ERROR, "Erro interno. Tente de novo"
    )


def register_error_handlers(app: FastAPI) -> None:
    for error_type in APP_ERRORS:
        app.add_exception_handler(error_type, handle_app_error)
    app.add_exception_handler(HTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
