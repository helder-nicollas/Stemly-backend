from pydantic import BaseModel


class CheckConfirmationLinkResponse(BaseModel):
    email: str
