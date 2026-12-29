from datetime import datetime
from uuid import UUID

from sqlalchemy import ARRAY, Double, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.models.base import Base


class MusicModel(Base):
    __tablename__ = "tb_musics"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("tb_users.id"), index=True)
    title: Mapped[str]
    original_filename: Mapped[str]
    file_path: Mapped[str]
    duration_seconds: Mapped[float]
    # Tempos em segundos, para o metrônomo. NULL: ainda não analisada, ou a análise
    # falhou. Lista vazia: analisada, mas sem batida.
    beats: Mapped[list[float] | None] = mapped_column(ARRAY(Double))
    downbeats: Mapped[list[float] | None] = mapped_column(ARRAY(Double))
    # Uma nota para cada batida: o quanto ela parece abrir um compasso. Serve para achar
    # os novos downbeats quando a pessoa corrige a fórmula.
    downbeat_scores: Mapped[list[float] | None] = mapped_column(ARRAY(Double))
    # A sugestão do detector ou a correção da pessoa, como "6/8".
    time_signature: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
