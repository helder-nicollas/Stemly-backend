from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class QueuedSeparation:
    id: UUID
    music_id: UUID
    status: str
