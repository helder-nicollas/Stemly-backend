from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL

ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    """Lê as configurações do .env ou das variáveis de ambiente."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, extra="ignore")

    postgres_user: str
    postgres_password: str
    postgres_db: str
    postgres_host: str
    postgres_port: int
    redis_host: str
    redis_port: int
    jwt_secret: str = Field(min_length=32)
    cookie_secure: bool = True
    # O endereço da página, usado nos links dos e-mails.
    frontend_url: str
    # "local" guarda os áudios em storage/, e "s3", em um bucket.
    music_storage: Literal["local", "s3"] = "local"

    @property
    def database_url(self) -> URL:
        return URL.create(
            "postgresql+psycopg",
            username=self.postgres_user,
            password=self.postgres_password,
            host=self.postgres_host,
            port=self.postgres_port,
            database=self.postgres_db,
        )

    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/0"


class S3Settings(BaseSettings):
    """O bucket dos áudios. Só é lido com MUSIC_STORAGE=s3."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE, env_prefix="S3_", extra="ignore"
    )

    endpoint_url: str
    # O endereço do bucket para o navegador, se for diferente do que a API usa.
    public_url: str = ""
    region: str
    access_key: str
    secret_key: str
    bucket: str


class SmtpSettings(BaseSettings):
    """O serviço de e-mail. Só é lido por quem envia."""

    model_config = SettingsConfigDict(
        env_file=ENV_FILE, env_prefix="SMTP_", extra="ignore"
    )

    host: str
    port: int
    # Sem usuário, envia sem login, como o MailHog aceita.
    username: str = ""
    password: str = ""
    # Criptografa a conexão. Só o MailHog, que é local, fica sem.
    starttls: bool = True
    # Quem aparece como remetente, como "Stemly <nao-responda@exemplo.com>".
    sender: str
