from pydantic import BaseModel, EmailStr, Field

from app.features.register_user.types.name import Name


class RegisterUserRequest(BaseModel):
    name: Name
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
