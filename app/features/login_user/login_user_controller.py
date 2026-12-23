from fastapi import Response
from pydantic import BaseModel, EmailStr, Field

from app.current_user import ACCESS_TOKEN_COOKIE
from app.features.login_user.login_user_use_case import LoginUserUseCase
from app.security import TOKEN_LIFETIME


class LoginUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class LoginUserController:
    def __init__(self, use_case: LoginUserUseCase, cookie_secure: bool) -> None:
        self._use_case = use_case
        self._cookie_secure = cookie_secure

    def login(self, body: LoginUserRequest, response: Response) -> None:
        token = self._use_case.execute(body.email, body.password)
        response.set_cookie(
            ACCESS_TOKEN_COOKIE,
            token,
            max_age=int(TOKEN_LIFETIME.total_seconds()),
            httponly=True,  # o JavaScript da página não consegue ler
            secure=self._cookie_secure,  # só viaja por HTTPS
            samesite="lax",  # outros sites não conseguem enviar pedidos com ele
        )

    def logout(self, response: Response) -> None:
        response.delete_cookie(
            ACCESS_TOKEN_COOKIE,
            httponly=True,
            secure=self._cookie_secure,
            samesite="lax",
        )
