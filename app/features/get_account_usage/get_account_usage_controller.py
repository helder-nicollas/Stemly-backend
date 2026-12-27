from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.features.get_account_usage.get_account_usage_use_case import (
    GetAccountUsageUseCase,
)


class GetAccountUsageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    musics_count: int
    storage_bytes: int


class GetAccountUsageController:
    def __init__(self, use_case: GetAccountUsageUseCase) -> None:
        self._use_case = use_case

    def handle(self, user_id: UUID) -> GetAccountUsageResponse:
        return GetAccountUsageResponse.model_validate(self._use_case.execute(user_id))
