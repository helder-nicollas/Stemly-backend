from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class MusicSummary:
    id: UUID
    title: str
    duration_seconds: float
    created_at: datetime
    status: str | None
    error_message: str | None
