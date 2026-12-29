from http import HTTPStatus

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.errors.handlers.build_error_response import build_error_response
from app.errors.handlers.to_field_error import to_field_error


def handle_validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
    # O valor enviado fica fora da resposta, porque pode ser uma senha.
    return build_error_response(
        HTTPStatus.UNPROCESSABLE_ENTITY,
        "Dados inválidos",
        [to_field_error(item) for item in error.errors()],
    )
