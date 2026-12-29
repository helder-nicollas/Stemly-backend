from pydantic import BaseModel, Field


class CheckConfirmationLinkRequest(BaseModel):
    token: str = Field(max_length=100)
