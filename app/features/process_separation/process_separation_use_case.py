import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID

from app.features.detect_beats.types.beat_analysis import BeatAnalysis
from app.features.detect_beats.types.original_music import OriginalMusic
from app.features.process_separation.errors.damaged_audio_error import (
    DamagedAudioError,
)
from app.features.process_separation.types.audio_separator import AudioSeparator
from app.features.process_separation.types.process_separation_repository import (
    ProcessSeparationRepository,
)
from app.features.process_separation.types.started_separation import StartedSeparation
from app.features.process_separation.types.stem_paths import StemPaths
from app.services.music_storage.types.music_storage import MusicStorage

logger = logging.getLogger(__name__)


class ProcessSeparationUseCase:
    def __init__(
        self,
        repository: ProcessSeparationRepository,
        storage: MusicStorage,
        separator: AudioSeparator,
        beat_analysis: BeatAnalysis,
    ) -> None:
        self._repository = repository
        self._storage = storage
        self._separator = separator
        self._beat_analysis = beat_analysis

    def execute(self, separation_id: UUID) -> None:
        separation = self._repository.start(separation_id)
        if separation is None:
            # A fila pode entregar o mesmo pedido duas vezes. O segundo é ignorado.
            logger.info("Nada a fazer para %s", separation_id)
            return

        logger.info("Separando %s", separation.id)
        try:
            stems = self._separate(separation)
        except Exception as error:
            logger.exception("Falha ao separar %s", separation.id)
            # O banco vem primeiro: se o armazenamento caiu, apagar também falha, e a
            # música não pode ficar presa em "processing".
            message = self._explain(error, separation.original_path)
            self._repository.fail(separation.id, message)
            self._storage.delete_stems(separation.music_id, separation.id)
            return

        # Antes de concluir, para o metrônomo já existir quando a música ficar pronta.
        # Se falhar, a separação continua valendo.
        self._beat_analysis.execute(
            OriginalMusic(id=separation.music_id, file_path=separation.original_path)
        )

        self._repository.complete(separation.id, stems)
        logger.info("Pronta: %s", separation.id)

    @staticmethod
    def _explain(error: Exception, original_path: str) -> str:
        """Aparece para a pessoa, então diz o que fazer. O detalhe fica no log."""
        if isinstance(error, DamagedAudioError):
            audio_format = Path(original_path).suffix.removeprefix(".").upper()
            return (
                f"{audio_format} mal formatado. "
                "Envie outro arquivo ou converta este para WAV ou FLAC."
            )
        return "Erro no nosso servidor. Apague esta música e envie de novo."

    def _separate(self, separation: StartedSeparation) -> dict[str, StemPaths]:
        """Separa em uma pasta temporária e guarda as faixas no armazenamento."""

        def save(path: Path) -> str:
            return self._storage.save_stem(separation.music_id, separation.id, path)

        with (
            self._storage.local_copy(separation.original_path) as source,
            TemporaryDirectory(prefix="stemly-") as folder,
        ):
            stems = self._separator.separate(source, Path(folder), separation.model)
            return {
                name: StemPaths(
                    file_path=save(files.download), stream_path=save(files.stream)
                )
                for name, files in stems.items()
            }
