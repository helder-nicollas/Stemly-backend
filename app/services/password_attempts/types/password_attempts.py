from abc import ABC, abstractmethod


class PasswordAttempts(ABC):
    @abstractmethod
    def register(self, account: str) -> None: ...

    @abstractmethod
    def clear(self, account: str) -> None: ...
