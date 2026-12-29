import numpy as np

# Um intervalo é regular se fica a menos de 12% da mediana.
REGULAR = 0.12

# Com menos batidas regulares seguidas do que isto, não há um andamento confiável.
MIN_REGULAR_BEATS = 8


def find_period(beats: np.ndarray) -> float | None:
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
