from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
from uuid import UUID


class StemNotFoundError(Exception):
    """A faixa não existe ou pertence a outro usuário."""


@dataclass(frozen=True)
class Stem:
    type: str
    music_title: str
    file_path: str
    stream_path: str


@dataclass(frozen=True)
class StemFile:
    # Um arquivo deste computador ou o endereço dele na nuvem.
    location: Path | str
    name: str


class GetStemRepository(Protocol):
    def find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem | None: ...


class StemFileStorage(Protocol):
    def locate(self, file_path: str, download_name: str | None) -> Path | str: ...


class GetStemUseCase:
    def __init__(self, repository: GetStemRepository, storage: StemFileStorage) -> None:
        self._repository = repository
        self._storage = storage

    def execute(
        self, separation_id: UUID, type: str, user_id: UUID, download: bool
    ) -> StemFile:
        """WAV para baixar, com toda a qualidade; MP3 para tocar, bem mais leve."""
        stem = self._repository.find(separation_id, type, user_id)
        if stem is None:
            raise StemNotFoundError
        file_path = stem.file_path if download else stem.stream_path
        name = f"{stem.music_title} - {stem.type}{Path(file_path).suffix}"
        try:
            location = self._storage.locate(file_path, name if download else None)
        except FileNotFoundError as error:
            raise StemNotFoundError from error
        return StemFile(location=location, name=name)
