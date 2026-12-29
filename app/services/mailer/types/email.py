from dataclasses import dataclass


@dataclass(frozen=True)
class Email:
    subject: str
    html: str
    # Para os programas de e-mail que não mostram HTML.
    text: str
