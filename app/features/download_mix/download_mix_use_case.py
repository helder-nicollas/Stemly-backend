from contextlib import ExitStack
from uuid import UUID

from app.features.download_mix.errors.silent_mix_error import SilentMixError
from app.features.download_mix.types.download_mix_repository import (
    DownloadMixRepository,
)
from app.features.download_mix.types.mix import Mix
from app.features.download_mix.types.stem_mixer import StemMixer
from app.features.get_separation.errors.separation_not_found_error import (
    SeparationNotFoundError,
)
from app.features.get_stem.errors.stem_not_found_error import StemNotFoundError
from app.services.music_storage.types.music_storage import MusicStorage


class DownloadMixUseCase:
    def __init__(
        self,
        repository: DownloadMixRepository,
        storage: MusicStorage,
        mixer: StemMixer,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._mixer = mixer

    def execute(
        self, separation_id: UUID, user_id: UUID, volumes: dict[str, float]
    ) -> Mix:
        music = self._repository.find(separation_id, user_id)
        if music is None:
            raise SeparationNotFoundError

        audible = {
            path: volumes[type]
            for type, path in music.stem_paths.items()
            if volumes[type] > 0
        }
        if not audible:
            raise SilentMixError

        with ExitStack() as copies:
            try:
                volumes_by_file = {
                    copies.enter_context(self._storage.local_copy(path)): volume
                    for path, volume in audible.items()
                }
            except FileNotFoundError as error:
                raise StemNotFoundError from error
            content = self._mixer.mix(volumes_by_file)
        return Mix(name=f"{music.title} - mix.mp3", content=content)
