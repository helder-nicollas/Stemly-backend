from abc import ABC, abstractmethod

from app.features.login_user.types.user_credentials import UserCredentials


class LoginUserRepository(ABC):
    @abstractmethod
    def find_by_email(self, email: str) -> UserCredentials | None: ...
