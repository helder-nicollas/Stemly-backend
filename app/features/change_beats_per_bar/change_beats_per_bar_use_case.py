from uuid import UUID

import numpy as np

from app.features.change_beats_per_bar.errors.rhythm_not_analyzed_error import (
    RhythmNotAnalyzedError,
)
from app.features.change_beats_per_bar.types.change_beats_per_bar_repository import (
    ChangeBeatsPerBarRepository,
)
from app.features.detect_beats.utils.find_downbeats import find_downbeats
from app.features.get_music.errors.music_not_found_error import MusicNotFoundError


class ChangeBeatsPerBarUseCase:
    def __init__(self, repository: ChangeBeatsPerBarRepository) -> None:
        self._repository = repository

    def execute(self, music_id: UUID, user_id: UUID, beats_per_bar: int) -> list[float]:
        """Salva a escolha e devolve as batidas que passam a abrir cada compasso."""
        music = self._repository.find_beats(music_id, user_id)
        if music is None:
            raise MusicNotFoundError
        if not music.beats or not music.downbeat_scores:
            raise RhythmNotAnalyzedError

        downbeats = find_downbeats(
            np.array(music.beats), np.array(music.downbeat_scores), beats_per_bar
        ).tolist()
        self._repository.save(music_id, beats_per_bar, downbeats)
        return downbeats
