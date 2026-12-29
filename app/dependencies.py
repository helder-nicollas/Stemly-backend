from redis import Redis

from app.config.settings import Settings
from app.services.jwt_token.jwt_token_service import JwtTokenService
from app.services.password_attempts.redis_password_attempts import RedisPasswordAttempts
from app.utils.access_token_cookie import AccessTokenCookie
from app.utils.argon2_password_hasher import Argon2PasswordHasher

token_service = JwtTokenService(Settings().jwt_secret)

password_hasher = Argon2PasswordHasher()

password_attempts = RedisPasswordAttempts(
    Redis.from_url(Settings().redis_url, socket_connect_timeout=2, socket_timeout=2)
)

access_token_cookie = AccessTokenCookie(secure=Settings().cookie_secure)
