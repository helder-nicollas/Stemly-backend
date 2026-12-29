from pathlib import Path
from uuid import UUID

from fastapi import Response
from fastapi.responses import FileResponse, RedirectResponse

from app.features.get_stem.get_stem_use_case import GetStemUseCase
from app.features.get_stem.stem_download_response import StemDownloadResponse


class GetStemController:
    def __init__(self, use_case: GetStemUseCase) -> None:
        self._use_case = use_case

    def handle(
        self, separation_id: UUID, type: str, user_id: UUID, download: bool
    ) -> Response:
        if download:
            return StemDownloadResponse(
                self._use_case.download(separation_id, type, user_id)
            )

        location = self._use_case.play(separation_id, type, user_id)
        # Na nuvem, o navegador baixa direto de lá, sem passar pela API.
        if not isinstance(location, Path):
            return RedirectResponse(location)
        # FileResponse envia o arquivo aos poucos e aceita pedidos de um trecho só
        # (Range). É isso que deixa o player pular para o meio da música.
        return FileResponse(
            location,
            media_type="audio/mpeg",
            headers={"Cache-Control": "private, max-age=3600"},
        )
