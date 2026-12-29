from app.features.request_confirmation.request_confirmation_request import (
    RequestConfirmationRequest,
)
from app.features.request_confirmation.request_confirmation_use_case import (
    RequestConfirmationUseCase,
)


class RequestConfirmationController:
    def __init__(self, use_case: RequestConfirmationUseCase) -> None:
        self._use_case = use_case

    def handle(self, body: RequestConfirmationRequest) -> None:
        self._use_case.execute(body.email)
