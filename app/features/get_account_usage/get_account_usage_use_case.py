from uuid import UUID

from app.features.get_account_usage.types.account_usage import AccountUsage
from app.features.get_account_usage.types.get_account_usage_repository import (
    GetAccountUsageRepository,
)
from app.services.music_storage.types.music_storage import MusicStorage


class GetAccountUsageUseCase:
    def __init__(
        self, repository: GetAccountUsageRepository, storage: MusicStorage
    ) -> None:
        self._repository = repository
        self._storage = storage

    def execute(self, user_id: UUID) -> AccountUsage:
        music_ids = self._repository.list_music_ids(user_id)
        return AccountUsage(
            musics_count=len(music_ids),
            storage_bytes=sum(map(self._storage.music_size, music_ids)),
        )
