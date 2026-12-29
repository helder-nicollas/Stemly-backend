import numpy as np

from app.features.detect_beats.types.time_signature import TimeSignature
from app.features.detect_beats.utils.is_fast_tempo import is_fast_tempo

BEATS_PER_BAR = range(2, 8)


def suggest_time_signature(beats: np.ndarray, scores: np.ndarray) -> TimeSignature:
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
        return "6/8" if is_fast_tempo(beats) else "6/4"
    return "7/8" if size == 7 else f"{size}/4"
