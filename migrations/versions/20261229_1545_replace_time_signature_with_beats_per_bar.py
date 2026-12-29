"""replace time signature with beats per bar

Revision ID: 3c1f7a9d42be
Revises: 119ef071816c
Create Date: 2026-12-29 15:45:00.000000
"""

import sqlalchemy as sa
from alembic import op

revision: str = "3c1f7a9d42be"
down_revision: str | None = "119ef071816c"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.add_column("tb_musics", sa.Column("beats_per_bar", sa.Integer(), nullable=True))
    # Em uma música lenta, 6/8 e 12/8 contavam 2 e 4 tempos. A quantidade de batidas em
    # cada compasso já gravado mostra qual foi o caso.
    op.execute(
        """
        UPDATE tb_musics
        SET beats_per_bar = CASE
            WHEN time_signature IN ('6/8', '12/8')
                AND cardinality(beats) < cardinality(downbeats)
                    * split_part(time_signature, '/', 1)::integer / 2
            THEN split_part(time_signature, '/', 1)::integer / 3
            ELSE split_part(time_signature, '/', 1)::integer
        END
        WHERE time_signature IS NOT NULL
        """
    )
    op.drop_column("tb_musics", "time_signature")


def downgrade() -> None:
    op.add_column("tb_musics", sa.Column("time_signature", sa.Text(), nullable=True))
    # Com 1 tempo, ou de 8 a 11, não havia fórmula. Essas músicas ficam sem nenhuma.
    op.execute(
        """
        UPDATE tb_musics
        SET time_signature = CASE
            WHEN beats_per_bar BETWEEN 2 AND 6 THEN beats_per_bar || '/4'
            WHEN beats_per_bar IN (7, 12) THEN beats_per_bar || '/8'
        END
        """
    )
    op.drop_column("tb_musics", "beats_per_bar")
