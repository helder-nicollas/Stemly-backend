import hashlib
from datetime import timedelta

from redis import Redis, RedisError

from app.errors.attempts_unavailable_error import AttemptsUnavailableError
from app.errors.too_many_attempts_error import TooManyAttemptsError
from app.services.password_attempts.types.password_attempts import PasswordAttempts

MAX_ATTEMPTS = 5

WINDOW = timedelta(minutes=15)


class RedisPasswordAttempts(PasswordAttempts):
    """Conta as tentativas de cada conta, em qualquer aparelho.

    O limite não é por IP porque uma turma no mesmo Wi-Fi chega com o mesmo, e uma
    pessoa bloquearia as outras.
    """

    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    def register(self, account: str) -> None:
        """Conta antes de conferir a senha, para pedidos juntos não furarem o limite."""
        key = self._key(account)
        try:
            with self._redis.pipeline() as pipeline:
                pipeline.incr(key)
                # nx: só a primeira tentativa marca o prazo, e as outras não o esticam.
                pipeline.expire(key, WINDOW, nx=True)
                attempts, _ = pipeline.execute()
        except RedisError as error:
            raise AttemptsUnavailableError from error
        if attempts > MAX_ATTEMPTS:
            raise TooManyAttemptsError

    def clear(self, account: str) -> None:
        """A senha estava certa, então a contagem recomeça."""
        try:
            self._redis.delete(self._key(account))
        except RedisError as error:
            raise AttemptsUnavailableError from error

    @staticmethod
    def _key(account: str) -> str:
        # O hash deixa os e-mails fora do Redis.
        return f"password_attempts:{hashlib.sha256(account.encode()).hexdigest()}"
