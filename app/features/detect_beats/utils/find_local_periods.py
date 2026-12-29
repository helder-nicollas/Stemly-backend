import numpy as np

from app.features.detect_beats.utils.find_period import REGULAR
from app.features.detect_beats.utils.to_scores import FPS

# Um trecho em outro andamento precisa durar estas batidas para valer.
MIN_TEMPO_BEATS = 48

# Dois andamentos a menos de 4% um do outro contam como o mesmo.
SAME_TEMPO = 0.04


def find_local_periods(beats: np.ndarray, main: float, length: int) -> np.ndarray:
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
