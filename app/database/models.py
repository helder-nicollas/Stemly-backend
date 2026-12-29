from datetime import datetime
from uuid import UUID

from sqlalchemy import (
    ARRAY,
    CheckConstraint,
    DateTime,
    Double,
    ForeignKey,
    MetaData,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    # Nomes previsíveis para índices e restrições. Sem isso, uma migration futura
    # não saberia o nome do que precisa alterar ou remover.
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {str: Text, datetime: DateTime(timezone=True)}


class UserModel(Base):
    __tablename__ = "tb_users"

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    # NULL: ainda não clicou no link do e-mail, então não consegue entrar.
    email_confirmed_at: Mapped[datetime | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class EmailTokenModel(Base):
    """Um link de uso único, pedido por e-mail."""

    __tablename__ = "tb_email_tokens"
    __table_args__ = (CheckConstraint("purpose IN ('confirm_email')", name="purpose"),)

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("tb_users.id", ondelete="CASCADE"), index=True
    )
    purpose: Mapped[str]
    # NULL até o worker enviar o e-mail.
    token_hash: Mapped[str | None] = mapped_column(unique=True)
    # Usar ou cancelar um link é trazer o vencimento para agora.
    expires_at: Mapped[datetime]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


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


class SeparationModel(Base):
    __tablename__ = "tb_separations"
    __table_args__ = (
        CheckConstraint(
            "status IN ('queued', 'processing', 'completed', 'failed')",
            name="status",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    music_id: Mapped[UUID] = mapped_column(
        ForeignKey("tb_musics.id", ondelete="CASCADE"), index=True
    )
    model: Mapped[str]
    status: Mapped[str] = mapped_column(server_default="queued")
    error_message: Mapped[str | None]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    started_at: Mapped[datetime | None]
    finished_at: Mapped[datetime | None]


class StemModel(Base):
    __tablename__ = "tb_stems"
    __table_args__ = (UniqueConstraint("separation_id", "type"),)

    id: Mapped[UUID] = mapped_column(
        primary_key=True, server_default=func.gen_random_uuid()
    )
    separation_id: Mapped[UUID] = mapped_column(
        ForeignKey("tb_separations.id", ondelete="CASCADE")
    )
    type: Mapped[str]
    file_path: Mapped[str]
    stream_path: Mapped[str]
