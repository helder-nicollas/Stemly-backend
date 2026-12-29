from fastapi import Response

from app.features.confirm_email.check_confirmation_link_request import (
    CheckConfirmationLinkRequest,
)
from app.features.confirm_email.check_confirmation_link_response import (
    CheckConfirmationLinkResponse,
)
from app.features.confirm_email.confirm_email_request import ConfirmEmailRequest
from app.features.confirm_email.confirm_email_use_case import ConfirmEmailUseCase
from app.utils.access_token_cookie import AccessTokenCookie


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
