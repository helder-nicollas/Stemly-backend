from uuid import UUID

from app.features.get_separation.get_separation_response import GetSeparationResponse
from app.features.get_separation.get_separation_use_case import GetSeparationUseCase


class GetSeparationController:
    def __init__(self, use_case: GetSeparationUseCase) -> None:
        self._use_case = use_case

    def handle(self, separation_id: UUID, user_id: UUID) -> GetSeparationResponse:
        separation = self._use_case.execute(separation_id, user_id)
        return GetSeparationResponse.model_validate(separation)
