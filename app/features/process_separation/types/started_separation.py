from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class StartedSeparation:
    id: UUID
    music_id: UUID
    model: str
    original_path: str
