"""Envia um e-mail de teste pela fila, para conferir a configuração."""

import sys

from app.config.smtp_settings import SmtpSettings
from app.services.mailer.email_renderer import EmailRenderer
from app.services.mailer.email_task import email_task
from app.services.mailer.smtp_mailer import SmtpMailer


@email_task("send_test_email")
def send_test_email(to: str) -> None:
    email = EmailRenderer().render("test", subject="E-mail de teste da Stemly")
    SmtpMailer(SmtpSettings()).send(to, email)


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(
            "Uso: python -m app.services.mailer.send_test_email joao@email.com"
        )
    send_test_email.delay(sys.argv[1])
    print("E-mail na fila. Quem envia é o worker de e-mails")


if __name__ == "__main__":
    main()
