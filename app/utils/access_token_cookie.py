from fastapi import Response

from app.services.jwt_token.jwt_token_service import TOKEN_LIFETIME

ACCESS_TOKEN_COOKIE = "access_token"


class AccessTokenCookie:
    """O cookie que guarda o login. O navegador só o apaga com as mesmas opções."""

    def __init__(self, secure: bool) -> None:
        self._secure = secure

    def set(self, response: Response, token: str) -> None:
        response.set_cookie(
            ACCESS_TOKEN_COOKIE,
            token,
            max_age=int(TOKEN_LIFETIME.total_seconds()),
            httponly=True,  # o JavaScript da página não consegue ler
            secure=self._secure,  # só viaja por HTTPS
            samesite="lax",  # outros sites não conseguem enviar pedidos com ele
        )

    def clear(self, response: Response) -> None:
        response.delete_cookie(
            ACCESS_TOKEN_COOKIE,
            httponly=True,
            secure=self._secure,
            samesite="lax",
        )
