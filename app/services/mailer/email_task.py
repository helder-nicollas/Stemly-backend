from collections.abc import Callable

from celery import Task

from app.celery_app import celery_app
from app.errors.mailer_unavailable_error import MailerUnavailableError

EMAIL_QUEUE = "emails"


def email_task(name: str) -> Callable[[Callable], Task]:
    """Uma tarefa que envia e-mail: tem fila própria e tenta de novo se falhar.

    Não passe senhas nem links secretos como argumento, porque eles ficariam legíveis
    na fila. Passe o id e deixe a tarefa buscar ou criar o resto.
    """
    return celery_app.task(
        name=name,
        queue=EMAIL_QUEUE,
        autoretry_for=(MailerUnavailableError,),
        # As esperas dobram, de até 10 segundos a até 2 minutos e 40.
        max_retries=5,
        retry_backoff=10,
    )
