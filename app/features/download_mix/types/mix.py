from dataclasses import dataclass


@dataclass(frozen=True)
class Mix:
    name: str
    content: bytes
