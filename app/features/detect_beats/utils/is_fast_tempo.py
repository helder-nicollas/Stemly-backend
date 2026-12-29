import numpy as np

# A partir daqui, em BPM, cada batida de um 6/8 é uma colcheia. Abaixo, vale três.
FAST = 120


def is_fast_tempo(beats: np.ndarray) -> bool:
    return 60 / np.median(np.diff(beats)) >= FAST
