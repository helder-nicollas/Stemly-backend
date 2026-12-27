from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import APIKeyCookie
from sqlalchemy import select

from app.access_token_cookie import ACCESS_TOKEN_COOKIE
from app.config import Settings
from app.database.models import UserModel
from app.database.session import SessionFactory
from app.security import InvalidTokenError, JwtTokenService

token_service = JwtTokenService(Settings().jwt_secret)
cookie_scheme = APIKeyCookie(name=ACCESS_TOKEN_COOKIE, auto_error=False)


def get_current_user_id(
    token: Annotated[str | None, Depends(cookie_scheme)],
) -> UUID:
    """Protege uma rota: sem login válido, responde 401."""
    if token is None:
        raise InvalidTokenError
    user_id = token_service.read_user_id(token)

    # O token pode continuar válido depois que a conta deixou de existir.
    with SessionFactory() as session:
        if session.scalar(select(UserModel.id).where(UserModel.id == user_id)) is None:
            raise InvalidTokenError
    return user_id


CurrentUserId = Annotated[UUID, Depends(get_current_user_id)]
