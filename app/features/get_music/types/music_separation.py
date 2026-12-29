from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class MusicSeparation:
    id: UUID
    model: str
    status: str
    error_message: str | None
    created_at: datetime
    finished_at: datetime | None
    stems: list[str]
