from pydantic import BaseModel

from app.errors.handlers.field_error import FieldError


class ErrorResponse(BaseModel):
    """O corpo de todo erro da API. "errors" só vem nos erros de validação."""

    detail: str
    errors: list[FieldError] | None = None
