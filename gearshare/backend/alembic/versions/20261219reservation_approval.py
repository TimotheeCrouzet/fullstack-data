"""ajouter l'approbation des réservations"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "20261219reservation01"
down_revision: Union[str, Sequence[str], None] = "20261219refresh01"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("statut_valide", "reservations", type_="check")
    op.create_check_constraint(
        "statut_valide",
        "reservations",
        "statut IN ('en_attente', 'active', 'refusee', 'annulee', 'terminee')",
    )
    op.alter_column(
        "reservations",
        "statut",
        existing_type=sa.String(length=20),
        existing_nullable=False,
        server_default=sa.text("'en_attente'"),
    )


def downgrade() -> None:
    # Keep new requests non-active if rolling back the approval workflow.
    op.execute(
        "UPDATE reservations SET statut = 'annulee' "
        "WHERE statut IN ('en_attente', 'refusee')"
    )
    op.drop_constraint("statut_valide", "reservations", type_="check")
    op.create_check_constraint(
        "statut_valide", "reservations", "statut IN ('active', 'annulee', 'terminee')"
    )
    op.alter_column(
        "reservations",
        "statut",
        existing_type=sa.String(length=20),
        existing_nullable=False,
        server_default=sa.text("'active'"),
    )
