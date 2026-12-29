from http import HTTPStatus

from fastapi import Request
from fastapi.responses import JSONResponse

from app.errors.handlers.build_error_response import build_error_response


def handle_unexpected_error(_: Request, __: Exception) -> JSONResponse:
    # O servidor registra o erro completo no terminal; o cliente não vê detalhes.
    return build_error_response(
        HTTPStatus.INTERNAL_SERVER_ERROR, "Erro interno. Tente de novo"
    )
