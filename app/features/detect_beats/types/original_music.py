from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class OriginalMusic:
    id: UUID
    file_path: str
