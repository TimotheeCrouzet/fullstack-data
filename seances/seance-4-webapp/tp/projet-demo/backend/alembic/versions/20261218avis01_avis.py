"""table des avis"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261218avis01"
down_revision: Union[str, Sequence[str], None] = "7108facc55f9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "avis",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("reservation_id", sa.BigInteger(), nullable=False),
        sa.Column("note", sa.Integer(), nullable=False),
        sa.Column("commentaire", sa.Text(), nullable=True),
        sa.CheckConstraint("note BETWEEN 1 AND 5", name="ck_avis_note_entre_1_et_5"),
        sa.ForeignKeyConstraint(
            ["reservation_id"], ["reservations.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reservation_id", name="uq_avis_reservation_id"),
    )


def downgrade() -> None:
    op.drop_table("avis")
