from sqlalchemy import inspect
from sqlalchemy.orm import Session


def test_contraintes_avis_sont_installees(db: Session) -> None:
    inspector = inspect(db.get_bind())

    assert {row["name"] for row in inspector.get_unique_constraints("avis")} == {
        "uq_avis_reservation_id"
    }
    assert {row["name"] for row in inspector.get_check_constraints("avis")} == {
        "ck_avis_note_entre_1_et_5"
    }
