from fastapi import Response

from app.features.login_user.login_user_request import LoginUserRequest
from app.features.login_user.login_user_use_case import LoginUserUseCase
from app.utils.access_token_cookie import AccessTokenCookie


class LoginUserController:
    def __init__(self, use_case: LoginUserUseCase, cookie: AccessTokenCookie) -> None:
        self._use_case = use_case
        self._cookie = cookie

    def login(self, body: LoginUserRequest, response: Response) -> None:
        self._cookie.set(response, self._use_case.execute(body.email, body.password))

    def logout(self, response: Response) -> None:
        self._cookie.clear(response)
