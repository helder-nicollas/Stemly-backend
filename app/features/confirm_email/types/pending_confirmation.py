from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PendingConfirmation:
    user_id: UUID
    email: str
    password_hash: str
