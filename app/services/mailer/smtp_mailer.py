import smtplib
import ssl
from email.message import EmailMessage

from app.config.smtp_settings import SmtpSettings
from app.errors.mailer_unavailable_error import MailerUnavailableError
from app.services.mailer.is_temporary_smtp_error import is_temporary_smtp_error
from app.services.mailer.types.email import Email

TIMEOUT_SECONDS = 15


class SmtpMailer:
    """Envia por SMTP, o padrão que quase todo serviço de e-mail aceita."""

    def __init__(self, settings: SmtpSettings) -> None:
        self._settings = settings

    def send(self, to: str, email: Email) -> None:
        message = EmailMessage()
        message["Subject"] = email.subject
        message["From"] = self._settings.sender
        message["To"] = to
        message.set_content(email.text)
        message.add_alternative(email.html, subtype="html")

        try:
            self._deliver(message)
        except smtplib.SMTPException as error:
            # Um erro definitivo, como um endereço que não existe, segue sem tradução:
            # tentar de novo não adianta.
            if is_temporary_smtp_error(error):
                raise MailerUnavailableError(str(error)) from error
            raise
        except OSError as error:
            raise MailerUnavailableError(str(error)) from error

    def _deliver(self, message: EmailMessage) -> None:
        settings = self._settings
        with smtplib.SMTP(
            settings.host, settings.port, timeout=TIMEOUT_SECONDS
        ) as smtp:
            if settings.starttls:
                smtp.starttls(context=ssl.create_default_context())
            if settings.username:
                smtp.login(settings.username, settings.password)
            smtp.send_message(message)
