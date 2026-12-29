from collections.abc import Callable, Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class StemDownload:
    name: str
    size: int
    chunks: Iterator[bytes]
    # Apaga a cópia temporária. Quem envia chama no fim, mesmo se o envio parar no meio.
    close: Callable[[], None]
