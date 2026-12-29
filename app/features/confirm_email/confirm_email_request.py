from pydantic import BaseModel, Field


class ConfirmEmailRequest(BaseModel):
    token: str = Field(max_length=100)
    password: str = Field(max_length=128)
