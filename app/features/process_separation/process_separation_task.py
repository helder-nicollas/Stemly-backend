from uuid import UUID

from sqlalchemy.exc import OperationalError

from app.celery_app import celery_app
from app.features.process_separation.build_process_separation_use_case import (
    build_process_separation_use_case,
)


# Se o banco cair, tenta de novo até ele voltar, com esperas de até 1 minuto.
@celery_app.task(
    name="process_separation",
    autoretry_for=(OperationalError,),
    max_retries=None,
    retry_backoff=True,
    retry_backoff_max=60,
)
def process_separation(separation_id: str) -> None:
    build_process_separation_use_case().execute(UUID(separation_id))
