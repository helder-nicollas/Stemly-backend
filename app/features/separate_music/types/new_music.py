from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class NewMusic:
    id: UUID
    user_id: UUID
    title: str
    original_filename: str
    file_path: str
    duration_seconds: float
