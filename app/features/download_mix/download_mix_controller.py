from typing import Annotated
from urllib.parse import quote
from uuid import UUID

from fastapi import Response
from pydantic import BaseModel, ConfigDict, Field

from app.features.download_mix.download_mix_use_case import DownloadMixUseCase

Volume = Annotated[float, Field(ge=0, le=1)]


class DownloadMixRequest(BaseModel):
    """Os volumes do player: 0 é sem som, e 1 é o máximo."""

    # Um nome de faixa errado vira erro, em vez de ser ignorado.
    model_config = ConfigDict(extra="forbid")

    vocals: Volume = 1
    drums: Volume = 1
    bass: Volume = 1
    other: Volume = 1


class DownloadMixController:
    def __init__(self, use_case: DownloadMixUseCase) -> None:
        self._use_case = use_case

    def handle(
        self, separation_id: UUID, user_id: UUID, volumes: DownloadMixRequest
    ) -> Response:
        mix = self._use_case.execute(separation_id, user_id, volumes.model_dump())
        return Response(
            mix.content,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": f"attachment; filename*=utf-8''{quote(mix.name)}"
            },
        )
