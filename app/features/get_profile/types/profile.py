from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class Profile:
    id: UUID
    name: str
    email: str
    created_at: datetime
