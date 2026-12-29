from abc import ABC, abstractmethod

from app.features.register_user.types.registered_user import RegisteredUser


class RegisterUserRepository(ABC):
    @abstractmethod
    def save_pending(self, name: str, email: str, password_hash: str) -> RegisteredUser:
        """Cria o cadastro ou substitui um que ainda não foi confirmado."""
        ...
