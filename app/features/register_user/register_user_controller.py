from app.features.register_user.register_user_request import RegisterUserRequest
from app.features.register_user.register_user_response import RegisterUserResponse
from app.features.register_user.register_user_use_case import RegisterUserUseCase


class RegisterUserController:
    def __init__(self, use_case: RegisterUserUseCase) -> None:
        self._use_case = use_case

    def handle(self, body: RegisterUserRequest) -> RegisterUserResponse:
        user = self._use_case.execute(body.name, body.email, body.password)
        return RegisterUserResponse.model_validate(user)
