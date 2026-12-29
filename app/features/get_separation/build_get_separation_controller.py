from app.database.session import SessionFactory
from app.features.get_separation.get_separation_controller import (
    GetSeparationController,
)
from app.features.get_separation.get_separation_repository import (
    SqlGetSeparationRepository,
)
from app.features.get_separation.get_separation_use_case import GetSeparationUseCase


def build_get_separation_controller() -> GetSeparationController:
    return GetSeparationController(
        GetSeparationUseCase(SqlGetSeparationRepository(SessionFactory))
    )
