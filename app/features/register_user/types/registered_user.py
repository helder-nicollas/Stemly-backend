from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class RegisteredUser:
    id: UUID
    name: str
    email: str
