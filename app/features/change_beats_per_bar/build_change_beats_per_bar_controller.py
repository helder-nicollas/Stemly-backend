from app.database.session import SessionFactory
from app.features.change_beats_per_bar.change_beats_per_bar_controller import (
    ChangeBeatsPerBarController,
)
from app.features.change_beats_per_bar.change_beats_per_bar_repository import (
    SqlChangeBeatsPerBarRepository,
)
from app.features.change_beats_per_bar.change_beats_per_bar_use_case import (
    ChangeBeatsPerBarUseCase,
)


def build_change_beats_per_bar_controller() -> ChangeBeatsPerBarController:
    return ChangeBeatsPerBarController(
        ChangeBeatsPerBarUseCase(SqlChangeBeatsPerBarRepository(SessionFactory))
    )
