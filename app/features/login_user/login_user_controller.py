from fastapi import Response
from pydantic import BaseModel, EmailStr, Field

from app.access_token_cookie import AccessTokenCookie
from app.features.login_user.login_user_use_case import LoginUserUseCase


class LoginUserRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=128)


class LoginUserController:
    def __init__(self, use_case: LoginUserUseCase, cookie: AccessTokenCookie) -> None:
        self._use_case = use_case
        self._cookie = cookie

    def login(self, body: LoginUserRequest, response: Response) -> None:
        self._cookie.set(response, self._use_case.execute(body.email, body.password))

    def logout(self, response: Response) -> None:
        self._cookie.clear(response)
