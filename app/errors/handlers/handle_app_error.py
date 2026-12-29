from fastapi import Request
from fastapi.responses import JSONResponse

from app.errors.handlers.app_errors import APP_ERRORS, ERROR_FIELDS
from app.errors.handlers.build_error_response import build_error_response
from app.errors.handlers.field_error import FieldError


def handle_app_error(_: Request, error: Exception) -> JSONResponse:
    status, detail = APP_ERRORS[type(error)]
    field = ERROR_FIELDS.get(type(error))
    errors = [FieldError(field=field, message=detail)] if field else None
    return build_error_response(status, detail, errors)
