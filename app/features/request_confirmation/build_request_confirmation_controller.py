from app.features.request_confirmation.build_request_confirmation import (
    build_request_confirmation,
)
from app.features.request_confirmation.request_confirmation_controller import (
    RequestConfirmationController,
)


def build_request_confirmation_controller() -> RequestConfirmationController:
    return RequestConfirmationController(build_request_confirmation())
