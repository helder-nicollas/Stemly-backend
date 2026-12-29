from abc import ABC, abstractmethod


class ConfirmationEmail(ABC):
    @abstractmethod
    def execute(self, email: str) -> None: ...
