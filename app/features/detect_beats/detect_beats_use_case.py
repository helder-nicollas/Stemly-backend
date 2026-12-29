import logging

from app.features.detect_beats.types.beat_analysis import BeatAnalysis
from app.features.detect_beats.types.beat_detector import BeatDetector
from app.features.detect_beats.types.detect_beats_repository import (
    DetectBeatsRepository,
)
from app.features.detect_beats.types.original_music import OriginalMusic
from app.services.music_storage.types.music_storage import MusicStorage

logger = logging.getLogger(__name__)


class DetectBeatsUseCase(BeatAnalysis):
    def __init__(
        self,
        repository: DetectBeatsRepository,
        storage: MusicStorage,
        detector: BeatDetector,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._detector = detector

    def execute(self, music: OriginalMusic) -> bool:
        """Uma falha aqui só deixa a música sem metrônomo, então não vira exceção."""
        try:
            with self._storage.local_copy(music.file_path) as source:
                rhythm = self._detector.detect(source)
        except Exception:
            logger.exception("Falha ao detectar as batidas de %s", music.id)
            return False
        self._repository.save(music.id, rhythm)
        logger.info("Batidas de %s: %d", music.id, len(rhythm.beats))
        return True
