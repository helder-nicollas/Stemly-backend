from app.database.session import SessionFactory
from app.features.separate_music.celery_separation_queue import CelerySeparationQueue
from app.features.separate_music.separate_music_controller import (
    SeparateMusicController,
)
from app.features.separate_music.separate_music_repository import (
    SqlSeparateMusicRepository,
)
from app.features.separate_music.separate_music_use_case import SeparateMusicUseCase
from app.features.separate_music.sphn_audio_inspector import SphnAudioInspector
from app.services.music_storage.get_music_storage import get_music_storage


def build_separate_music_controller() -> SeparateMusicController:
    return SeparateMusicController(
        SeparateMusicUseCase(
            repository=SqlSeparateMusicRepository(SessionFactory),
            storage=get_music_storage(),
            inspector=SphnAudioInspector(),
            queue=CelerySeparationQueue(),
        )
    )
