import numpy as np

# Cada batida pode vir até 25% antes ou 30% depois do esperado.
EARLIEST, LATEST = 0.75, 1.3

# Quanto pesa manter o andamento, em relação a seguir cada batida do modelo.
TEMPO_WEIGHT = 40


def track_beats(scores: np.ndarray, periods: np.ndarray) -> np.ndarray:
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
