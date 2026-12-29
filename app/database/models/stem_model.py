from uuid import UUID

from sqlalchemy import ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database.models.base import Base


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
