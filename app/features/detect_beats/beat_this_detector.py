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

MODEL = "final0"
MODEL_FPS = 50
# O modelo responde a cada 20 ms. Interpolar para 5 ms deixa o clique mais preciso.
UPSAMPLE = 4
FPS = MODEL_FPS * UPSAMPLE

# Um intervalo é regular se fica a menos de 12% da mediana.
REGULAR = 0.12
# Com menos batidas regulares seguidas do que isto, não há um andamento confiável.
MIN_REGULAR_BEATS = 8

# Quanto pesa manter o andamento, em relação a seguir cada batida do modelo.
TEMPO_WEIGHT = 40
BEATS_PER_BAR = range(2, 8)
# Quantas notas altas de início de compasso valem uma mudança na contagem.
RECOUNT_COST = 4


class BeatThisDetector:
    """
    O modelo Beat This! acerta onde o ritmo é claro, mas pula batidas em trechos calmos.
    Por isso, as notas que ele dá a cada instante passam por um segundo passo, que
    procura a sequência de batidas com boas notas e andamento contínuo.
    """

    def __init__(self) -> None:
        self._models: dict[str, Audio2Frames] = {}
        self._pick_beats = Postprocessor(type="minimal", fps=MODEL_FPS)

    def detect(self, source: Path) -> Rhythm:
        audio, sample_rate = sphn.read(source)
        beat_logits, downbeat_logits = run_on_best_device(
            lambda device: self._load_model(device)(audio.T, sample_rate)
        )

        period = _find_period(self._pick_beats(beat_logits, downbeat_logits)[0])
        if period is None:
            return Rhythm(beats=[], downbeats=[])

        frames = _track(_to_scores(beat_logits), period * FPS)
        bars = _find_bars(_to_scores(downbeat_logits)[frames])
        beats = (frames / FPS).round(3)
        return Rhythm(beats=beats.tolist(), downbeats=beats[bars].tolist())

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


def _track(scores: np.ndarray, period: float) -> np.ndarray:
    """
    Programação dinâmica: para cada instante, guarda a melhor sequência de batidas que
    termina nele. No fim, percorre o caminho de volta a partir do melhor final.
    """
    gaps = np.arange(int(0.75 * period), int(1.3 * period) + 1)
    cost = TEMPO_WEIGHT * np.log(gaps / period) ** 2
    total = scores.copy()
    previous = np.full(len(scores), -1)
    for frame in range(gaps[-1], len(scores)):
        options = total[frame - gaps] - cost
        best = options.argmax()
        total[frame] += options[best]
        previous[frame] = frame - gaps[best]

    last = max(len(total) - round(period), 0)
    frame = last + int(total[last:].argmax())
    path = []
    while frame >= 0:
        path.append(frame)
        frame = previous[frame]
    return np.array(path[::-1])


def _find_bars(scores: np.ndarray) -> np.ndarray:
    """
    Testa compassos de 2 a 7 batidas. No certo, uma posição tem nota alta, e todas as
    outras têm nota baixa. Devolve quais batidas abrem um compasso.
    """
    contrasts = {}
    for size in BEATS_PER_BAR:
        means = [scores[start::size].mean() for start in range(size)]
        second, first = np.sort(means)[-2:]
        contrasts[size] = first - second
    return _align_bars(scores, max(contrasts, key=lambda size: contrasts[size]))


def _align_bars(scores: np.ndarray, size: int) -> np.ndarray:
    """
    Algoritmo de Viterbi: acha a melhor posição de cada batida no compasso. Mudar a
    contagem no meio tem um custo, que só compensa quando várias notas a contradizem.
    """
    gains = scores - scores.mean()
    total = np.zeros(size)
    origins = np.zeros((len(scores), size), dtype=int)
    for beat, gain in enumerate(gains):
        # A posição 0 é o começo do compasso. O normal é avançar uma posição.
        advanced = np.roll(total, 1)
        best = int(total.argmax())
        restarts = total[best] - RECOUNT_COST > advanced
        origins[beat] = np.where(restarts, best, np.roll(np.arange(size), 1))
        total = np.where(restarts, total[best] - RECOUNT_COST, advanced)
        total[0] += gain

    position = int(total.argmax())
    downbeats = []
    for beat in range(len(scores) - 1, -1, -1):
        if position == 0:
            downbeats.append(beat)
        position = origins[beat][position]
    return np.array(downbeats[::-1])
