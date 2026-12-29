"""Importar qualquer tabela carrega todas, porque uma aponta para a outra."""

from app.database.models.base import Base
from app.database.models.email_token_model import EmailTokenModel
from app.database.models.music_model import MusicModel
from app.database.models.separation_model import SeparationModel
from app.database.models.stem_model import StemModel
from app.database.models.user_model import UserModel

__all__ = [
    "Base",
    "EmailTokenModel",
    "MusicModel",
    "SeparationModel",
    "StemModel",
    "UserModel",
]
