from uuid import UUID

from sqlalchemy import select

from app.config.settings import Settings
from app.config.smtp_settings import SmtpSettings
from app.database.models.email_token_model import EmailTokenModel
from app.database.models.user_model import UserModel
from app.database.session import SessionFactory
from app.features.request_confirmation.request_confirmation_use_case import (
    LINK_LIFETIME,
    LINK_PURPOSE,
)
from app.services.email_tokens.sql_email_tokens import SqlEmailTokens
from app.services.mailer.email_renderer import EmailRenderer
from app.services.mailer.email_task import email_task
from app.services.mailer.smtp_mailer import SmtpMailer


@email_task("send_confirmation_email")
def send_confirmation_email(request_id: str) -> None:
    tokens = SqlEmailTokens(SessionFactory, LINK_PURPOSE, LINK_LIFETIME)
    token = tokens.create_token(UUID(request_id))
    if token is None:
        return

    with SessionFactory() as session:
        user = session.scalars(
            select(UserModel)
            .join(EmailTokenModel)
            .where(EmailTokenModel.id == UUID(request_id))
        ).one()

    email = EmailRenderer().render(
        "confirm_email",
        subject="Confirme seu cadastro",
        name=user.name,
        # Depois do #, o token não vai para o servidor da página nem para os logs dele.
        link=f"{Settings().frontend_url.rstrip('/')}/confirm-email#token={token}",
        hours=int(LINK_LIFETIME.total_seconds() // 3600),
    )
    SmtpMailer(SmtpSettings()).send(user.email, email)
