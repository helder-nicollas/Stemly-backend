from app.database.session import SessionFactory
from app.features.request_confirmation.celery_confirmation_email_queue import (
    CeleryConfirmationEmailQueue,
)
from app.features.request_confirmation.request_confirmation_repository import (
    SqlPendingUsers,
)
from app.features.request_confirmation.request_confirmation_use_case import (
    LINK_LIFETIME,
    LINK_PURPOSE,
    RequestConfirmationUseCase,
)
from app.services.email_tokens.sql_email_tokens import SqlEmailTokens


def build_request_confirmation() -> RequestConfirmationUseCase:
    return RequestConfirmationUseCase(
        users=SqlPendingUsers(SessionFactory),
        tokens=SqlEmailTokens(SessionFactory, LINK_PURPOSE, LINK_LIFETIME),
        queue=CeleryConfirmationEmailQueue(),
    )
