from uuid import UUID

from app.features.get_separation.errors.separation_not_found_error import (
    SeparationNotFoundError,
)
from app.features.get_separation.types.get_separation_repository import (
    GetSeparationRepository,
)
from app.features.get_separation.types.separation_details import SeparationDetails


class GetSeparationUseCase:
    def __init__(self, repository: GetSeparationRepository) -> None:
        self._repository = repository

    def execute(self, separation_id: UUID, user_id: UUID) -> SeparationDetails:
        separation = self._repository.find(separation_id, user_id)
        if separation is None:
            raise SeparationNotFoundError
        return separation
