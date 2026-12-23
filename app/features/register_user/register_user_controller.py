from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, StringConstraints

from app.features.register_user.register_user_use_case import RegisterUserUseCase

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
]


class RegisterUserRequest(BaseModel):
    name: Name
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: str


class RegisterUserController:
    def __init__(self, use_case: RegisterUserUseCase) -> None:
        self._use_case = use_case

    def handle(self, body: RegisterUserRequest) -> RegisterUserResponse:
        user = self._use_case.execute(body.name, body.email, body.password)
        return RegisterUserResponse.model_validate(user)
