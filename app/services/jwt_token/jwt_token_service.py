from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt

from app.errors.invalid_token_error import InvalidTokenError
from app.services.jwt_token.types.token_issuer import TokenIssuer

TOKEN_LIFETIME = timedelta(days=1)


class JwtTokenService(TokenIssuer):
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
