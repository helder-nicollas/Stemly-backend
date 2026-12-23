import wave
from collections.abc import Iterator
from contextlib import ExitStack
from pathlib import Path

import lameenc
import numpy as np

BITRATE = 192
# De 0 (mais lento) a 9. O padrão leva o dobro do tempo com um resultado equivalente.
ENCODER_QUALITY = 5
BLOCK_FRAMES = 2**18
INT16_MAX = 32767


class LameStemMixer:
    """Soma as faixas em blocos de 6 segundos, para não carregar a música inteira."""

    def mix(self, volumes: dict[Path, float]) -> bytes:
        # A soma pode passar do volume máximo e distorcer. A primeira leitura acha o
        # pico, e a segunda abaixa tudo por igual, sem mudar o equilíbrio.
        peak = max(
            (float(np.abs(block).max()) for block in self._blocks(volumes)), default=0
        )
        scale = min(INT16_MAX / peak, 1) if peak else 1

        with wave.open(str(next(iter(volumes)))) as file:
            encoder = lameenc.Encoder()
            encoder.silence()
            encoder.set_bit_rate(BITRATE)
            encoder.set_quality(ENCODER_QUALITY)
            encoder.set_in_sample_rate(file.getframerate())
            encoder.set_channels(file.getnchannels())

        mp3 = bytearray()
        for block in self._blocks(volumes):
            mp3 += encoder.encode((block * scale).astype("<i2").tobytes())
        return bytes(mp3 + encoder.flush())

    @staticmethod
    def _blocks(volumes: dict[Path, float]) -> Iterator[np.ndarray]:
        with ExitStack() as stack:
            stems = [
                (stack.enter_context(wave.open(str(path))), volume)
                for path, volume in volumes.items()
            ]
            while True:
                # As faixas têm o mesmo tamanho: todas acabam no mesmo bloco.
                blocks = [
                    np.frombuffer(file.readframes(BLOCK_FRAMES), "<i2")
                    * np.float32(volume)
                    for file, volume in stems
                ]
                if not blocks[0].size:
                    return
                yield np.sum(blocks, axis=0)
