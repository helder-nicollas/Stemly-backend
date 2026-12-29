"""Analisa as músicas separadas antes de existir o metrônomo ou a fórmula."""

import logging

from app.database.session import SessionFactory
from app.features.detect_beats.beat_this_detector import BeatThisDetector
from app.features.detect_beats.detect_beats_repository import SqlDetectBeatsRepository
from app.features.detect_beats.detect_beats_use_case import DetectBeatsUseCase
from app.services.music_storage.get_music_storage import get_music_storage


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    repository = SqlDetectBeatsRepository(SessionFactory)
    musics = repository.list_missing()
    if not musics:
        print("Nenhuma música para analisar")
        return

    use_case = DetectBeatsUseCase(repository, get_music_storage(), BeatThisDetector())
    done = sum(use_case.execute(music) for music in musics)
    print(f"{done} de {len(musics)} músicas analisadas")


if __name__ == "__main__":
    main()
