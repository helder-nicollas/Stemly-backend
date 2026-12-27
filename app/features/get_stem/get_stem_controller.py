from pathlib import Path
from urllib.parse import quote
from uuid import UUID

from fastapi import Response
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from starlette.types import Receive, Scope, Send

from app.features.get_stem.get_stem_use_case import GetStemUseCase, StemDownload


class StemDownloadResponse(StreamingResponse):
    """Envia a faixa em pedaços e a fecha no fim, mesmo se a pessoa cancelar."""

    def __init__(self, stem: StemDownload) -> None:
        name = quote(stem.name, safe="")
        super().__init__(
            stem.chunks,
            media_type="audio/wav",
            headers={
                # Com o tamanho, o navegador mostra o progresso.
                "Content-Length": str(stem.size),
                "Content-Disposition": f"attachment; filename*=utf-8''{name}",
            },
        )
        self._stem = stem

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        try:
            await super().__call__(scope, receive, send)
        finally:
            self._stem.close()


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
