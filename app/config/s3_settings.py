from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config.settings import ENV_FILE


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
