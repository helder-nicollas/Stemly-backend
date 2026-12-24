from functools import lru_cache
from uuid import UUID

from sqlalchemy.exc import OperationalError

from app.celery_app import celery_app
from app.database.session import SessionFactory
from app.features.detect_beats.detect_beats_repository import SqlDetectBeatsRepository
from app.features.detect_beats.detect_beats_use_case import DetectBeatsUseCase
from app.features.process_separation.process_separation_repository import (
    SqlProcessSeparationRepository,
)
from app.features.process_separation.process_separation_use_case import (
    ProcessSeparationUseCase,
)
from app.music_storage import LocalMusicStorage


@lru_cache
def get_use_case() -> ProcessSeparationUseCase:
    # Importado aqui para a API não carregar o PyTorch ao publicar na fila.
    from app.features.detect_beats.beat_this_detector import BeatThisDetector
    from app.features.process_separation.demucs_audio_separator import (
        DemucsAudioSeparator,
    )

    storage = LocalMusicStorage()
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


# Se o banco cair, tenta de novo até ele voltar, com esperas de até 1 minuto.
@celery_app.task(
    name="process_separation",
    autoretry_for=(OperationalError,),
    max_retries=None,
    retry_backoff=True,
    retry_backoff_max=60,
)
def process_separation(separation_id: str) -> None:
    get_use_case().execute(UUID(separation_id))
