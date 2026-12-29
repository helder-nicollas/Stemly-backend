from abc import ABC, abstractmethod

from pwdlib import PasswordHash


class PasswordHasher(ABC):
    @abstractmethod
    def hash(self, password: str) -> str: ...

    @abstractmethod
    def verify(self, password: str, password_hash: str | None) -> bool: ...


class Argon2PasswordHasher(PasswordHasher):
    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()
        self._dummy_hash = self._hasher.hash("senha de ninguém")

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, password: str, password_hash: str | None) -> bool:
        # Sem usuário, compara com um hash qualquer. Assim a resposta demora o mesmo
        # tempo e não revela quais e-mails têm conta.
        matches = self._hasher.verify(password, password_hash or self._dummy_hash)
        return matches and password_hash is not None
