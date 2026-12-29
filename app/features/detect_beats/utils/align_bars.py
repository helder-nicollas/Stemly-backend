import numpy as np

# Quantas notas altas de início de compasso valem uma mudança na contagem.
RECOUNT_COST = 4


def align_bars(scores: np.ndarray, size: int) -> np.ndarray:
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
