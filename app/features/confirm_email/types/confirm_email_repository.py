from abc import ABC, abstractmethod

from app.features.confirm_email.types.pending_confirmation import PendingConfirmation


class ConfirmEmailRepository(ABC):
    @abstractmethod
    def find(self, token: str) -> PendingConfirmation | None: ...

    @abstractmethod
    def confirm(self, token: str, confirmation: PendingConfirmation) -> bool: ...
