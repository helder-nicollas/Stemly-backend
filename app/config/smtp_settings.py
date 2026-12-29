from pydantic_settings import BaseSettings, SettingsConfigDict

from app.config.settings import ENV_FILE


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
