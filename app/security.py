from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from pwdlib import PasswordHash

TOKEN_LIFETIME = timedelta(days=1)


class InvalidTokenError(Exception):
    """O token é falso, está corrompido ou expirou."""


class Argon2PasswordHasher:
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


class JwtTokenService:
    def __init__(self, secret: str) -> None:
        self._secret = secret

    def issue(self, user_id: UUID) -> str:
        now = datetime.now(UTC)
        return jwt.encode(
            {"sub": str(user_id), "iat": now, "exp": now + TOKEN_LIFETIME},
            self._secret,
            algorithm="HS256",
        )

    def read_user_id(self, token: str) -> UUID:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=["HS256"],
                options={"require": ["sub", "exp"]},
            )
            return UUID(payload["sub"])
        except (jwt.InvalidTokenError, ValueError) as error:
            raise InvalidTokenError from error
