from urllib.parse import quote
from uuid import UUID

from fastapi import Response

from app.features.download_mix.download_mix_request import DownloadMixRequest
from app.features.download_mix.download_mix_use_case import DownloadMixUseCase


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
