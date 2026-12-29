from uuid import UUID

from app.features.change_time_signature.change_time_signature_request import (
    ChangeTimeSignatureRequest,
)
from app.features.change_time_signature.change_time_signature_response import (
    ChangeTimeSignatureResponse,
)
from app.features.change_time_signature.change_time_signature_use_case import (
    ChangeTimeSignatureUseCase,
)


class ChangeTimeSignatureController:
    def __init__(self, use_case: ChangeTimeSignatureUseCase) -> None:
        self._use_case = use_case

    def handle(
        self, music_id: UUID, user_id: UUID, body: ChangeTimeSignatureRequest
    ) -> ChangeTimeSignatureResponse:
        downbeats = self._use_case.execute(music_id, user_id, body.time_signature)
        return ChangeTimeSignatureResponse(
            time_signature=body.time_signature, downbeats=downbeats
        )
