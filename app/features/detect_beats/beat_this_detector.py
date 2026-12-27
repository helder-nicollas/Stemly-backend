import os
from pathlib import Path

import certifi
import numpy as np
import sphn
import torch
from beat_this.inference import Audio2Frames
from beat_this.model.postprocessor import Postprocessor

from app.compute import run_on_best_device
from app.features.detect_beats.detect_beats_use_case import Rhythm
from app.features.detect_beats.time_signature import find_downbeats, suggest

MODEL = "final0"
MODEL_FPS = 50
# O modelo responde a cada 20 ms. Interpolar para 5 ms deixa o clique mais preciso.
UPSAMPLE = 4
FPS = MODEL_FPS * UPSAMPLE

# Um intervalo é regular se fica a menos de 12% da mediana.
REGULAR = 0.12
# Com menos batidas regulares seguidas do que isto, não há um andamento confiável.
MIN_REGULAR_BEATS = 8

# Um trecho em outro andamento precisa durar estas batidas para valer.
MIN_TEMPO_BEATS = 48
# Dois andamentos a menos de 4% um do outro contam como o mesmo.
SAME_TEMPO = 0.04
# Cada batida pode vir até 25% antes ou 30% depois do esperado.
EARLIEST, LATEST = 0.75, 1.3

# Quanto pesa manter o andamento, em relação a seguir cada batida do modelo.
TEMPO_WEIGHT = 40


class BeatThisDetector:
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
        period = _find_period(raw_beats)
        if period is None:
            return Rhythm()

        scores = _to_scores(beat_logits)
        frames = _track(scores, _find_local_periods(raw_beats, period, len(scores)))
        beats = (frames / FPS).round(3)
        downbeat_scores = _to_scores(downbeat_logits)[frames].round(3)
        signature = suggest(beats, downbeat_scores)
        downbeats = find_downbeats(beats, downbeat_scores, signature)
        return Rhythm(
            beats=beats.tolist(),
            downbeats=downbeats.tolist(),
            downbeat_scores=downbeat_scores.tolist(),
            time_signature=signature,
        )

    def _load_model(self, device: str) -> Audio2Frames:
        # Carrega só aqui: se o download do modelo falhar, a separação não é afetada.
        if device not in self._models:
            # O Python de alguns computadores não encontra os certificados do sistema.
            os.environ.setdefault("SSL_CERT_FILE", certifi.where())
            # Na primeira vez, baixa o modelo (81 MB) para o cache do PyTorch.
            self._models[device] = Audio2Frames(MODEL, device)
        return self._models[device]


def _to_scores(logits: torch.Tensor) -> np.ndarray:
    """Uma nota de 0 a 1 para cada 5 ms."""
    scores = torch.sigmoid(logits).cpu().numpy()
    frames = np.arange(len(scores))
    return np.interp(np.arange(len(scores) * UPSAMPLE) / UPSAMPLE, frames, scores)


def _find_period(beats: np.ndarray) -> float | None:
    """Os segundos entre batidas, medidos no maior trecho regular da música."""
    if len(beats) < MIN_REGULAR_BEATS:
        return None
    gaps = np.diff(beats)
    is_regular = np.abs(gaps / np.median(gaps) - 1) < REGULAR

    breaks = np.flatnonzero(~np.concatenate(([False], is_regular, [False])))
    longest = np.diff(breaks).argmax()
    run = beats[breaks[longest] : breaks[longest + 1]]
    if len(run) < MIN_REGULAR_BEATS:
        return None
    return float(np.polyfit(np.arange(len(run)), run, 1)[0])


def _find_local_periods(beats: np.ndarray, main: float, length: int) -> np.ndarray:
    """
    Quantos instantes de 5 ms separam as batidas, em cada ponto da música. Vale o
    andamento principal, menos nos trechos longos e regulares que seguem outro.
    """
    periods = np.full(length, main * FPS)
    gaps = np.diff(beats)
    local = np.array([np.median(gaps[max(0, i - 8) : i + 9]) for i in range(len(gaps))])
    # O dobro e a metade são o mesmo pulso, contado de outro jeito.
    for ratio in (0.5, 1, 2):
        local[np.abs(local / (main * ratio) - 1) < 2 * SAME_TEMPO] = main

    start = 0
    while start < len(gaps):
        is_other = np.abs(local[start:] / local[start] - 1) >= SAME_TEMPO
        end = start + int(is_other.argmax()) if is_other.any() else len(gaps)
        is_regular = np.abs(gaps[start:end] / local[start] - 1) < REGULAR
        if (
            local[start] != main
            and end - start >= MIN_TEMPO_BEATS
            and is_regular.mean() > 0.8
        ):
            run = beats[start:end]
            first = 0 if start == 0 else int(beats[start] * FPS)
            period = np.polyfit(np.arange(len(run)), run, 1)[0]
            periods[first : int(beats[end] * FPS)] = period * FPS
        start = end
    return periods


def _track(scores: np.ndarray, periods: np.ndarray) -> np.ndarray:
    """
    Programação dinâmica: para cada instante, guarda a melhor sequência de batidas que
    termina nele. No fim, percorre o caminho de volta a partir do melhor final.
    """
    gaps = np.arange(int(EARLIEST * periods.min()), int(LATEST * periods.max()) + 1)
    costs = {
        period: np.where(
            (gaps >= int(EARLIEST * period)) & (gaps <= int(LATEST * period)),
            TEMPO_WEIGHT * np.log(gaps / period) ** 2,
            np.inf,
        )
        for period in np.unique(periods)
    }
    total = scores.copy()
    previous = np.full(len(scores), -1)
    for frame in range(gaps[-1], len(scores)):
        options = total[frame - gaps] - costs[periods[frame]]
        best = options.argmax()
        total[frame] += options[best]
        previous[frame] = frame - gaps[best]

    last = max(len(total) - round(periods[-1]), 0)
    frame = last + int(total[last:].argmax())
    path = []
    while frame >= 0:
        path.append(frame)
        frame = previous[frame]
    return np.array(path[::-1])
