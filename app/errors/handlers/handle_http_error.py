from http import HTTPStatus

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.errors.handlers.build_error_response import build_error_response

FRAMEWORK_MESSAGES = {
    HTTPStatus.NOT_FOUND: "Rota não encontrada",
    HTTPStatus.METHOD_NOT_ALLOWED: "Método não permitido nesta rota",
}


def handle_http_error(_: Request, error: HTTPException) -> JSONResponse:
    detail = FRAMEWORK_MESSAGES.get(error.status_code, error.detail)
    return build_error_response(error.status_code, detail, headers=error.headers)
