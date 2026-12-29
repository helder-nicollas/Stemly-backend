"""
Liga a contagem do detector à fórmula de compasso escrita na partitura, como 6/8. Fica
fora do detector para a API recalcular os compassos sem carregar o PyTorch.
"""

import numpy as np

from app.features.detect_beats.types.time_signature import TimeSignature
from app.features.detect_beats.utils.align_bars import align_bars
from app.features.detect_beats.utils.is_fast_tempo import is_fast_tempo


def find_downbeats(
    beats: np.ndarray, scores: np.ndarray, signature: TimeSignature
) -> np.ndarray:
    """
    Os tempos que abrem cada compasso. Cada nota, de 0 a 1, diz o quanto a batida parece
    abrir um.
    """
    size = int(signature.split("/")[0])
    if signature in ("6/8", "12/8") and not is_fast_tempo(beats):
        size //= 3
    return beats[align_bars(scores, size)]
