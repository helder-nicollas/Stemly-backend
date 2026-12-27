from dataclasses import dataclass
from typing import Protocol
from uuid import UUID


@dataclass(frozen=True)
class AccountUsage:
    musics_count: int
    storage_bytes: int


class GetAccountUsageRepository(Protocol):
    def list_music_ids(self, user_id: UUID) -> list[UUID]: ...


class MusicSizes(Protocol):
    def music_size(self, music_id: UUID) -> int: ...


class GetAccountUsageUseCase:
    def __init__(
        self, repository: GetAccountUsageRepository, storage: MusicSizes
    ) -> None:
        self._repository = repository
        self._storage = storage

    def execute(self, user_id: UUID) -> AccountUsage:
        music_ids = self._repository.list_music_ids(user_id)
        return AccountUsage(
            musics_count=len(music_ids),
            storage_bytes=sum(map(self._storage.music_size, music_ids)),
        )
