import smtplib


def is_temporary_smtp_error(error: smtplib.SMTPException) -> bool:
    """No SMTP, os códigos 4xx pedem para tentar depois, e os 5xx são definitivos."""
    if isinstance(error, smtplib.SMTPRecipientsRefused):
        return all(code < 500 for code, _ in error.recipients.values())
    if isinstance(error, smtplib.SMTPResponseException):
        return error.smtp_code < 500
    return isinstance(error, smtplib.SMTPServerDisconnected)
