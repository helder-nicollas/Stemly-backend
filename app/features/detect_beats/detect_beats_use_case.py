import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol
from uuid import UUID

from app.features.detect_beats.time_signature import TimeSignature

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Rhythm:
    """Tempos em segundos. Em uma música sem batida, tudo fica vazio."""

    beats: list[float] = field(default_factory=list)
    # As batidas que abrem cada compasso. Todas também estão em beats.
    downbeats: list[float] = field(default_factory=list)
    # Uma nota de 0 a 1 para cada batida: o quanto ela parece abrir um compasso.
    downbeat_scores: list[float] = field(default_factory=list)
    time_signature: TimeSignature | None = None


@dataclass(frozen=True)
class OriginalMusic:
    id: UUID
    file_path: str


class BeatDetector(Protocol):
    def detect(self, source: Path) -> Rhythm: ...


class OriginalStorage(Protocol):
    def absolute(self, file_path: str) -> Path: ...


class DetectBeatsRepository(Protocol):
    def save(self, music_id: UUID, rhythm: Rhythm) -> None: ...


class DetectBeatsUseCase:
    def __init__(
        self,
        repository: DetectBeatsRepository,
        storage: OriginalStorage,
        detector: BeatDetector,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._detector = detector

    def execute(self, music: OriginalMusic) -> bool:
        """Uma falha aqui só deixa a música sem metrônomo, então não vira exceção."""
        try:
            rhythm = self._detector.detect(self._storage.absolute(music.file_path))
        except Exception:
            logger.exception("Falha ao detectar as batidas de %s", music.id)
            return False
        self._repository.save(music.id, rhythm)
        logger.info("Batidas de %s: %d", music.id, len(rhythm.beats))
        return True
