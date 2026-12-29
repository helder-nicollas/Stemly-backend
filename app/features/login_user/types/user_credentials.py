from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class UserCredentials:
    id: UUID
    password_hash: str
    is_confirmed: bool
