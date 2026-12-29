from app.database.session import SessionFactory
from app.features.update_profile.update_profile_controller import (
    UpdateProfileController,
)
from app.features.update_profile.update_profile_repository import (
    SqlUpdateProfileRepository,
)
from app.features.update_profile.update_profile_use_case import UpdateProfileUseCase


def build_update_profile_controller() -> UpdateProfileController:
    return UpdateProfileController(
        UpdateProfileUseCase(SqlUpdateProfileRepository(SessionFactory))
    )
