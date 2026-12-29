from celery import Celery

from app.config.settings import Settings

celery_app = Celery(
    "stemly",
    broker=Settings().redis_url,
    include=[
        "app.features.process_separation.process_separation_task",
        "app.features.request_confirmation.send_confirmation_email_task",
        "app.services.mailer.send_test_email",
    ],
)

celery_app.conf.update(
    # Uma música por vez: duas juntas podem esgotar a memória da placa de vídeo.
    # O pool "solo" também é o que funciona no Windows.
    worker_pool="solo",
    worker_prefetch_multiplier=1,
    # O pedido só sai da fila quando a tarefa termina. Se o worker cair no meio,
    # o Redis entrega o pedido de novo depois de visibility_timeout segundos.
    task_acks_late=True,
    broker_transport_options={"visibility_timeout": 600},
    broker_connection_retry_on_startup=True,
    # O resultado fica no Postgres, então o Celery não precisa guardar nada.
    task_ignore_result=True,
)
