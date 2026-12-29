import numpy as np

# Compassos maiores são raros. A pessoa pode corrigir até 12.
CANDIDATES = range(2, 8)


def suggest_beats_per_bar(scores: np.ndarray) -> int:
    """
    Testa compassos de 2 a 7 batidas. No certo, uma posição tem nota alta, e todas as
    outras têm nota baixa.
    """
    contrasts = {}
    for size in CANDIDATES:
        means = [scores[start::size].mean() for start in range(size)]
        second, first = np.sort(means)[-2:]
        contrasts[size] = first - second
    return max(contrasts, key=lambda size: contrasts[size])
