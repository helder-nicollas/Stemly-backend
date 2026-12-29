"""add email confirmation

Revision ID: 119ef071816c
Revises: 5ea792b6cd89
Create Date: 2026-12-27 21:36:17.035791
"""

import sqlalchemy as sa
from alembic import op

revision: str = "119ef071816c"
down_revision: str | None = "5ea792b6cd89"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "tb_email_tokens",
        sa.Column(
            "id", sa.Uuid(), server_default=sa.text("gen_random_uuid()"), nullable=False
        ),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("purpose", sa.Text(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "purpose IN ('confirm_email')", name=op.f("ck_tb_email_tokens_purpose")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["tb_users.id"],
            name=op.f("fk_tb_email_tokens_user_id"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_tb_email_tokens")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_tb_email_tokens_token_hash")),
    )
    op.create_index(
        op.f("ix_tb_email_tokens_user_id"), "tb_email_tokens", ["user_id"], unique=False
    )
    op.add_column(
        "tb_users",
        sa.Column("email_confirmed_at", sa.DateTime(timezone=True), nullable=True),
    )
    # Quem já tinha conta continua entrando sem precisar confirmar.
    op.execute("UPDATE tb_users SET email_confirmed_at = created_at")


def downgrade() -> None:
    op.drop_column("tb_users", "email_confirmed_at")
    op.drop_index(op.f("ix_tb_email_tokens_user_id"), table_name="tb_email_tokens")
    op.drop_table("tb_email_tokens")
