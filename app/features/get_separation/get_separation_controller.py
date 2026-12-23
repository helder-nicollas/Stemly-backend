from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.get_separation.get_separation_use_case import GetSeparationUseCase


class GetSeparationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    music_id: UUID
    title: str
    status: str
    error_message: str | None
    stems: list[str]


class GetSeparationController:
    def __init__(self, use_case: GetSeparationUseCase) -> None:
        self._use_case = use_case

    def handle(self, separation_id: UUID, user_id: UUID) -> GetSeparationResponse:
        separation = self._use_case.execute(separation_id, user_id)
        return GetSeparationResponse.model_validate(separation)
