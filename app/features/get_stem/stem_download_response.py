from urllib.parse import quote

from fastapi.responses import StreamingResponse
from starlette.types import Receive, Scope, Send

from app.features.get_stem.types.stem_download import StemDownload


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
