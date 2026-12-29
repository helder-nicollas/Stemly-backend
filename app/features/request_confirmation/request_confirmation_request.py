from pydantic import BaseModel, EmailStr


class RequestConfirmationRequest(BaseModel):
    email: EmailStr
