from app.database.session import SessionFactory
from app.features.get_account_usage.get_account_usage_controller import (
    GetAccountUsageController,
)
from app.features.get_account_usage.get_account_usage_repository import (
    SqlGetAccountUsageRepository,
)
from app.features.get_account_usage.get_account_usage_use_case import (
    GetAccountUsageUseCase,
)
from app.services.music_storage.get_music_storage import get_music_storage


def build_get_account_usage_controller() -> GetAccountUsageController:
    return GetAccountUsageController(
        GetAccountUsageUseCase(
            SqlGetAccountUsageRepository(SessionFactory), get_music_storage()
        )
    )
