from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.models.base import Base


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
