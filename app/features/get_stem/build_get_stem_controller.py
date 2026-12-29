from app.database.session import SessionFactory
from app.features.get_stem.get_stem_controller import GetStemController
from app.features.get_stem.get_stem_repository import SqlGetStemRepository
from app.features.get_stem.get_stem_use_case import GetStemUseCase
from app.features.get_stem.soundfile_wav_converter import SoundFileWavConverter
from app.services.music_storage.get_music_storage import get_music_storage


def build_get_stem_controller() -> GetStemController:
    return GetStemController(
        GetStemUseCase(
            repository=SqlGetStemRepository(SessionFactory),
            storage=get_music_storage(),
            converter=SoundFileWavConverter(),
        )
    )
