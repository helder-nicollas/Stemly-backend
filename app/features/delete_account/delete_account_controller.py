from uuid import UUID

from fastapi import Response
from pydantic import BaseModel, Field

from app.access_token_cookie import AccessTokenCookie
from app.features.delete_account.delete_account_use_case import DeleteAccountUseCase


class DeleteAccountRequest(BaseModel):
    password: str = Field(max_length=128)


class DeleteAccountController:
    def __init__(
        self, use_case: DeleteAccountUseCase, cookie: AccessTokenCookie
    ) -> None:
        self._use_case = use_case
        self._cookie = cookie

    def handle(
        self, user_id: UUID, body: DeleteAccountRequest, response: Response
    ) -> None:
        self._use_case.execute(user_id, body.password)
        self._cookie.clear(response)
