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
    path: Path
    name: str


class GetStemRepository(Protocol):
    def find(self, separation_id: UUID, type: str, user_id: UUID) -> Stem | None: ...


class StemFileStorage(Protocol):
    def absolute(self, file_path: str) -> Path: ...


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
        path = self._storage.absolute(stem.file_path if download else stem.stream_path)
        if not path.is_file():
            raise StemNotFoundError
        return StemFile(
            path=path, name=f"{stem.music_title} - {stem.type}{path.suffix}"
        )
