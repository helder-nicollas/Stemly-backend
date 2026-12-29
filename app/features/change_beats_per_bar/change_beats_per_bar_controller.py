from uuid import UUID

from app.features.change_beats_per_bar.change_beats_per_bar_request import (
    ChangeBeatsPerBarRequest,
)
from app.features.change_beats_per_bar.change_beats_per_bar_response import (
    ChangeBeatsPerBarResponse,
)
from app.features.change_beats_per_bar.change_beats_per_bar_use_case import (
    ChangeBeatsPerBarUseCase,
)


class ChangeBeatsPerBarController:
    def __init__(self, use_case: ChangeBeatsPerBarUseCase) -> None:
        self._use_case = use_case

    def handle(
        self, music_id: UUID, user_id: UUID, body: ChangeBeatsPerBarRequest
    ) -> ChangeBeatsPerBarResponse:
        downbeats = self._use_case.execute(music_id, user_id, body.beats_per_bar)
        return ChangeBeatsPerBarResponse(
            beats_per_bar=body.beats_per_bar, downbeats=downbeats
        )
