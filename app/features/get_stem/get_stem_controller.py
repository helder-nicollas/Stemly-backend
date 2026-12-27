from uuid import UUID

from fastapi import Response
from fastapi.responses import FileResponse, RedirectResponse

from app.features.get_stem.get_stem_use_case import GetStemUseCase

MEDIA_TYPES = {".mp3": "audio/mpeg", ".wav": "audio/wav"}


class GetStemController:
    def __init__(self, use_case: GetStemUseCase) -> None:
        self._use_case = use_case

    def handle(
        self, separation_id: UUID, type: str, user_id: UUID, download: bool
    ) -> Response:
        stem = self._use_case.execute(separation_id, type, user_id, download)
        # Na nuvem, o navegador baixa direto de lá, sem passar pela API.
        if isinstance(stem.location, str):
            return RedirectResponse(stem.location)
        # FileResponse envia o arquivo aos poucos e aceita pedidos de um trecho só
        # (Range). É isso que deixa o player pular para o meio da música.
        return FileResponse(
            stem.location,
            media_type=MEDIA_TYPES[stem.location.suffix],
            filename=stem.name,
            content_disposition_type="attachment" if download else "inline",
            headers={"Cache-Control": "private, max-age=3600"},
        )
