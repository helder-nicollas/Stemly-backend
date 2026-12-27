"""
Liga a contagem do detector à fórmula de compasso escrita na partitura, como 6/8. Fica
fora do detector para a API recalcular os compassos sem carregar o PyTorch.
"""

from typing import Literal

import numpy as np

TimeSignature = Literal["2/4", "3/4", "4/4", "5/4", "6/4", "6/8", "7/8", "12/8"]

# A partir daqui, em BPM, cada batida de um 6/8 é uma colcheia. Abaixo, vale três.
FAST = 120

BEATS_PER_BAR = range(2, 8)
# Quantas notas altas de início de compasso valem uma mudança na contagem.
RECOUNT_COST = 4


def suggest(beats: np.ndarray, scores: np.ndarray) -> TimeSignature:
    """
    Testa compassos de 2 a 7 batidas. No certo, uma posição tem nota alta, e todas as
    outras têm nota baixa.
    """
    contrasts = {}
    for size in BEATS_PER_BAR:
        means = [scores[start::size].mean() for start in range(size)]
        second, first = np.sort(means)[-2:]
        contrasts[size] = first - second

    size = max(contrasts, key=lambda size: contrasts[size])
    if size == 6:
        return "6/8" if _is_fast(beats) else "6/4"
    return "7/8" if size == 7 else f"{size}/4"


def find_downbeats(
    beats: np.ndarray, scores: np.ndarray, signature: TimeSignature
) -> np.ndarray:
    """
    Os tempos que abrem cada compasso. Cada nota, de 0 a 1, diz o quanto a batida parece
    abrir um.
    """
    size = int(signature.split("/")[0])
    if signature in ("6/8", "12/8") and not _is_fast(beats):
        size //= 3
    return beats[_align_bars(scores, size)]


def _is_fast(beats: np.ndarray) -> bool:
    return 60 / np.median(np.diff(beats)) >= FAST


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
