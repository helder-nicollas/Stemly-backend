from pydantic import BaseModel, Field


class DeleteAccountRequest(BaseModel):
    password: str = Field(max_length=128)
