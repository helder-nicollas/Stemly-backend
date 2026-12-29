import os
from pathlib import Path

import certifi
import sphn
from beat_this.inference import Audio2Frames
from beat_this.model.postprocessor import Postprocessor

from app.features.detect_beats.types.beat_detector import BeatDetector
from app.features.detect_beats.types.rhythm import Rhythm
from app.features.detect_beats.utils.find_downbeats import find_downbeats
from app.features.detect_beats.utils.find_local_periods import find_local_periods
from app.features.detect_beats.utils.find_period import find_period
from app.features.detect_beats.utils.suggest_beats_per_bar import (
    suggest_beats_per_bar,
)
from app.features.detect_beats.utils.to_scores import FPS, MODEL_FPS, to_scores
from app.features.detect_beats.utils.track_beats import track_beats
from app.utils.run_on_best_device import run_on_best_device

MODEL = "final0"


class BeatThisDetector(BeatDetector):
    """
    O modelo Beat This! acerta onde o ritmo é claro, mas pula batidas em trechos calmos.
    Por isso, as notas que ele dá a cada instante passam por um segundo passo, que
    procura a sequência de batidas com boas notas e andamento contínuo. O andamento pode
    mudar no meio da música, então cada instante tem o seu.
    """

    def __init__(self) -> None:
        self._models: dict[str, Audio2Frames] = {}
        self._pick_beats = Postprocessor(type="minimal", fps=MODEL_FPS)

    def detect(self, source: Path) -> Rhythm:
        audio, sample_rate = sphn.read(source)
        beat_logits, downbeat_logits = run_on_best_device(
            lambda device: self._load_model(device)(audio.T, sample_rate)
        )

        raw_beats = self._pick_beats(beat_logits, downbeat_logits)[0]
        period = find_period(raw_beats)
        if period is None:
            return Rhythm()

        scores = to_scores(beat_logits)
        frames = track_beats(scores, find_local_periods(raw_beats, period, len(scores)))
        beats = (frames / FPS).round(3)
        downbeat_scores = to_scores(downbeat_logits)[frames].round(3)
        beats_per_bar = suggest_beats_per_bar(downbeat_scores)
        downbeats = find_downbeats(beats, downbeat_scores, beats_per_bar)
        return Rhythm(
            beats=beats.tolist(),
            downbeats=downbeats.tolist(),
            downbeat_scores=downbeat_scores.tolist(),
            beats_per_bar=beats_per_bar,
        )

    def _load_model(self, device: str) -> Audio2Frames:
        # Carrega só aqui: se o download do modelo falhar, a separação não é afetada.
        if device not in self._models:
            # O Python de alguns computadores não encontra os certificados do sistema.
            os.environ.setdefault("SSL_CERT_FILE", certifi.where())
            # Na primeira vez, baixa o modelo (81 MB) para o cache do PyTorch.
            self._models[device] = Audio2Frames(MODEL, device)
        return self._models[device]
