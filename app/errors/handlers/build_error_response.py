from fastapi.responses import JSONResponse

from app.errors.handlers.error_response import ErrorResponse
from app.errors.handlers.field_error import FieldError


def build_error_response(
    status: int,
    detail: str,
    errors: list[FieldError] | None = None,
    headers: dict[str, str] | None = None,
) -> JSONResponse:
    body = ErrorResponse(detail=detail, errors=errors)
    return JSONResponse(body.model_dump(exclude_none=True), status, headers)
