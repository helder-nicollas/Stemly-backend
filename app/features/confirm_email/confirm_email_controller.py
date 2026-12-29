from fastapi import Response
from pydantic import BaseModel, Field

from app.access_token_cookie import AccessTokenCookie
from app.features.confirm_email.confirm_email_use_case import ConfirmEmailUseCase


class CheckConfirmationLinkRequest(BaseModel):
    token: str = Field(max_length=100)


class CheckConfirmationLinkResponse(BaseModel):
    email: str


class ConfirmEmailRequest(BaseModel):
    token: str = Field(max_length=100)
    password: str = Field(max_length=128)


class ConfirmEmailController:
    def __init__(
        self, use_case: ConfirmEmailUseCase, cookie: AccessTokenCookie
    ) -> None:
        self._use_case = use_case
        self._cookie = cookie

    def check(
        self, body: CheckConfirmationLinkRequest
    ) -> CheckConfirmationLinkResponse:
        email = self._use_case.find_email(body.token)
        return CheckConfirmationLinkResponse(email=email)

    def confirm(self, body: ConfirmEmailRequest, response: Response) -> None:
        self._cookie.set(response, self._use_case.execute(body.token, body.password))
