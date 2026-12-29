from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class MusicSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    duration_seconds: float
    created_at: datetime
    status: str | None
    # Só quando a separação falha: o motivo, pronto para mostrar.
    error_message: str | None
