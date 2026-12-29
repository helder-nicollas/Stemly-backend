import logging
from collections.abc import Callable

import torch

logger = logging.getLogger(__name__)


def run_on_best_device[T](work: Callable[[str], T]) -> T:
    """Usa a placa de vídeo, se houver uma. Se ela falhar, refaz na CPU."""
    device = torch.accelerator.current_accelerator(check_available=True)
    if device is not None:
        try:
            return work(device.type)
        except RuntimeError:
            logger.warning("Falha na placa de vídeo. Usando a CPU", exc_info=True)
    return work("cpu")
