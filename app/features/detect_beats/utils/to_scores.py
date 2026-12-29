import numpy as np
import torch

MODEL_FPS = 50

# O modelo responde a cada 20 ms. Interpolar para 5 ms deixa o clique mais preciso.
UPSAMPLE = 4

FPS = MODEL_FPS * UPSAMPLE


def to_scores(logits: torch.Tensor) -> np.ndarray:
    """Uma nota de 0 a 1 para cada 5 ms."""
    scores = torch.sigmoid(logits).cpu().numpy()
    frames = np.arange(len(scores))
    return np.interp(np.arange(len(scores) * UPSAMPLE) / UPSAMPLE, frames, scores)
