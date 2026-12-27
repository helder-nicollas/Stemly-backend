from contextlib import AbstractContextManager, ExitStack
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID

from app.features.get_separation.get_separation_use_case import SeparationNotFoundError
from app.features.get_stem.get_stem_use_case import StemNotFoundError


class SilentMixError(Exception):
    """Todas as faixas estão sem som."""


@dataclass(frozen=True)
class SeparatedMusic:
    title: str
    stem_paths: dict[str, str]


@dataclass(frozen=True)
class Mix:
    name: str
    content: bytes


class DownloadMixRepository(Protocol):
    def find(self, separation_id: UUID, user_id: UUID) -> SeparatedMusic | None: ...


class StemFileStorage(Protocol):
    def local_copy(self, file_path: str) -> AbstractContextManager[Path]: ...


class StemMixer(Protocol):
    def mix(self, volumes: dict[Path, float]) -> bytes: ...


class DownloadMixUseCase:
    def __init__(
        self,
        repository: DownloadMixRepository,
        storage: StemFileStorage,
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
