from uuid import UUID

import numpy as np

from app.features.change_time_signature.errors.rhythm_not_analyzed_error import (
    RhythmNotAnalyzedError,
)
from app.features.change_time_signature.types.change_time_signature_repository import (
    ChangeTimeSignatureRepository,
)
from app.features.detect_beats.types.time_signature import TimeSignature
from app.features.detect_beats.utils.find_downbeats import find_downbeats
from app.features.get_music.errors.music_not_found_error import MusicNotFoundError


class ChangeTimeSignatureUseCase:
    def __init__(self, repository: ChangeTimeSignatureRepository) -> None:
        self._repository = repository

    def execute(
        self, music_id: UUID, user_id: UUID, signature: TimeSignature
    ) -> list[float]:
        """Salva a fórmula e devolve as batidas que passam a abrir cada compasso."""
        music = self._repository.find_beats(music_id, user_id)
        if music is None:
            raise MusicNotFoundError
        if not music.beats or not music.downbeat_scores:
            raise RhythmNotAnalyzedError

        downbeats = find_downbeats(
            np.array(music.beats), np.array(music.downbeat_scores), signature
        ).tolist()
        self._repository.save(music_id, signature, downbeats)
        return downbeats
