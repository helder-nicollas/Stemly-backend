from app.database.session import SessionFactory
from app.features.download_mix.download_mix_controller import DownloadMixController
from app.features.download_mix.download_mix_repository import SqlDownloadMixRepository
from app.features.download_mix.download_mix_use_case import DownloadMixUseCase
from app.features.download_mix.lame_stem_mixer import LameStemMixer
from app.services.music_storage.get_music_storage import get_music_storage


def build_download_mix_controller() -> DownloadMixController:
    return DownloadMixController(
        DownloadMixUseCase(
            repository=SqlDownloadMixRepository(SessionFactory),
            storage=get_music_storage(),
            mixer=LameStemMixer(),
        )
    )
