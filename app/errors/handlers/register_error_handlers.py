from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException

from app.errors.handlers.app_errors import APP_ERRORS
from app.errors.handlers.handle_app_error import handle_app_error
from app.errors.handlers.handle_http_error import handle_http_error
from app.errors.handlers.handle_unexpected_error import handle_unexpected_error
from app.errors.handlers.handle_validation_error import handle_validation_error


def register_error_handlers(app: FastAPI) -> None:
    for error_type in APP_ERRORS:
        app.add_exception_handler(error_type, handle_app_error)
    app.add_exception_handler(HTTPException, handle_http_error)
    app.add_exception_handler(RequestValidationError, handle_validation_error)
    app.add_exception_handler(Exception, handle_unexpected_error)
