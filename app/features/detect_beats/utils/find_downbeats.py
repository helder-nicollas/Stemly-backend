"""Fica fora do detector para a API recalcular os compassos sem carregar o PyTorch."""

import numpy as np

from app.features.detect_beats.utils.align_bars import align_bars


def find_downbeats(
    beats: np.ndarray, scores: np.ndarray, beats_per_bar: int
) -> np.ndarray:
    """
    Os tempos que abrem cada compasso. Cada nota, de 0 a 1, diz o quanto a batida parece
    abrir um.
    """
    return beats[align_bars(scores, beats_per_bar)]
