from app.database.session import SessionFactory
from app.features.change_time_signature.change_time_signature_controller import (
    ChangeTimeSignatureController,
)
from app.features.change_time_signature.change_time_signature_repository import (
    SqlChangeTimeSignatureRepository,
)
from app.features.change_time_signature.change_time_signature_use_case import (
    ChangeTimeSignatureUseCase,
)


def build_change_time_signature_controller() -> ChangeTimeSignatureController:
    return ChangeTimeSignatureController(
        ChangeTimeSignatureUseCase(SqlChangeTimeSignatureRepository(SessionFactory))
    )
