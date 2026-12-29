from dataclasses import dataclass


@dataclass(frozen=True)
class AccountUsage:
    musics_count: int
    storage_bytes: int
