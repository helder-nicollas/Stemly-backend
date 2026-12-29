from functools import lru_cache

from app.database.session import SessionFactory
from app.features.detect_beats.detect_beats_repository import SqlDetectBeatsRepository
from app.features.detect_beats.detect_beats_use_case import DetectBeatsUseCase
from app.features.process_separation.process_separation_repository import (
    SqlProcessSeparationRepository,
)
from app.features.process_separation.process_separation_use_case import (
    ProcessSeparationUseCase,
)
from app.services.music_storage.get_music_storage import get_music_storage


@lru_cache
def build_process_separation_use_case() -> ProcessSeparationUseCase:
    # Importado aqui para a API não carregar o PyTorch ao publicar na fila.
    from app.features.detect_beats.beat_this_detector import BeatThisDetector
    from app.features.process_separation.demucs_audio_separator import (
        DemucsAudioSeparator,
    )

    storage = get_music_storage()
    return ProcessSeparationUseCase(
        repository=SqlProcessSeparationRepository(SessionFactory),
        storage=storage,
        separator=DemucsAudioSeparator(),
        beat_analysis=DetectBeatsUseCase(
            repository=SqlDetectBeatsRepository(SessionFactory),
            storage=storage,
            detector=BeatThisDetector(),
        ),
    )
