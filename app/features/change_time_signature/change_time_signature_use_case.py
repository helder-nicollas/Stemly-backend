from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

import numpy as np

from app.features.detect_beats.time_signature import TimeSignature, find_downbeats
from app.features.get_music.get_music_use_case import MusicNotFoundError


class RhythmNotAnalyzedError(Exception):
    """Sem as batidas e as notas delas, não dá para achar os compassos."""


@dataclass(frozen=True)
class AnalyzedBeats:
    beats: list[float] | None
    downbeat_scores: list[float] | None


class ChangeTimeSignatureRepository(Protocol):
    def find_beats(self, music_id: UUID, user_id: UUID) -> AnalyzedBeats | None: ...

    def save(
        self, music_id: UUID, signature: TimeSignature, downbeats: list[float]
    ) -> None: ...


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
