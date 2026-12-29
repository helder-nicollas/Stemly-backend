from pydantic import BaseModel

from app.features.register_user.types.name import Name


class UpdateProfileRequest(BaseModel):
    name: Name
