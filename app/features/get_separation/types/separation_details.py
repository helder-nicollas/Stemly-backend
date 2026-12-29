from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class SeparationDetails:
    id: UUID
    music_id: UUID
    title: str
    status: str
    error_message: str | None
    stems: list[str]
