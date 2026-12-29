from app.database.session import SessionFactory
from app.features.get_profile.get_profile_controller import GetProfileController
from app.features.get_profile.get_profile_repository import SqlGetProfileRepository
from app.features.get_profile.get_profile_use_case import GetProfileUseCase


def build_get_profile_controller() -> GetProfileController:
    return GetProfileController(
        GetProfileUseCase(SqlGetProfileRepository(SessionFactory))
    )
