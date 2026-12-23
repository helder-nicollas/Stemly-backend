from uuid import UUID

from sqlalchemy.dialects.postgresql import insert

from app.database.models import UserModel
from app.database.session import SessionFactory

DEV_USER_ID = UUID("00000000-0000-0000-0000-000000000001")


# TEMPORÁRIO: ainda não há login, então toda música pertence a este usuário local.
# Quando houver, só esta função muda: ela passa a ler o usuário da sessão.
def get_current_user_id() -> UUID:
    with SessionFactory.begin() as session:
        session.execute(
            insert(UserModel)
            .values(
                id=DEV_USER_ID,
                name="Usuário local",
                email="dev@localhost",
                password_hash="!",
            )
            .on_conflict_do_nothing()
        )
    return DEV_USER_ID
