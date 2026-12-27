from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


@dataclass(frozen=True)
class Email:
    subject: str
    html: str
    # Para os programas de e-mail que não mostram HTML.
    text: str


class EmailRenderer:
    """Monta um e-mail a partir de templates/<template>.html e <template>.txt."""

    def __init__(self) -> None:
        self._templates = Environment(
            loader=FileSystemLoader(TEMPLATES_DIR),
            # No HTML, o que a pessoa digitou, como o nome, não vira código.
            autoescape=select_autoescape(["html"]),
            # Uma variável esquecida vira erro, em vez de um espaço em branco.
            undefined=StrictUndefined,
        )

    def render(self, template: str, subject: str, **values: object) -> Email:
        def content(extension: str) -> str:
            file = self._templates.get_template(f"{template}.{extension}")
            return file.render(subject=subject, **values)

        return Email(subject=subject, html=content("html"), text=content("txt"))
