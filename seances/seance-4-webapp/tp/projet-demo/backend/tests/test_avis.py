from sqlalchemy import inspect
from sqlalchemy.orm import Session
import pytest
from pydantic import ValidationError

from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models import Reservation, User
from app.repositories.avis import AvisRepository
from app.schemas.avis import AvisCreate
from app.services.avis import AvisService


def test_contraintes_avis_sont_installees(db: Session) -> None:
    inspector = inspect(db.get_bind())

    assert {row["name"] for row in inspector.get_unique_constraints("avis")} == {
        "uq_avis_reservation_id"
    }
    assert {row["name"] for row in inspector.get_check_constraints("avis")} == {
        "ck_avis_note_entre_1_et_5"
    }


def test_ac_02_1_emprunteur_ajoute_avis_pret_termine(
    db: Session, reservation_active: Reservation, bob: User
) -> None:
    reservation_active.statut = "terminee"

    avis = AvisService(AvisRepository(db)).create(
        reservation_active.id,
        AvisCreate(note=5, commentaire="Très bon prêt"),
        current_user_id=bob.id,
    )

    assert (avis.reservation_id, avis.note, avis.commentaire) == (
        reservation_active.id,
        5,
        "Très bon prêt",
    )


def test_ac_02_3_seul_emprunteur_peut_laisser_avis(
    db: Session, reservation_active: Reservation, alice: User
) -> None:
    reservation_active.statut = "terminee"

    with pytest.raises(ForbiddenError):
        AvisService(AvisRepository(db)).create(
            reservation_active.id, AvisCreate(note=4), current_user_id=alice.id
        )


def test_ac_02_4_avis_refuse_si_pret_non_termine(
    db: Session, reservation_active: Reservation, bob: User
) -> None:
    with pytest.raises(ConflictError):
        AvisService(AvisRepository(db)).create(
            reservation_active.id, AvisCreate(note=4), current_user_id=bob.id
        )


def test_ac_02_5_un_seul_avis_par_reservation(
    db: Session, reservation_active: Reservation, bob: User
) -> None:
    reservation_active.statut = "terminee"
    service = AvisService(AvisRepository(db))
    service.create(reservation_active.id, AvisCreate(note=4), current_user_id=bob.id)

    with pytest.raises(ConflictError):
        service.create(reservation_active.id, AvisCreate(note=5), current_user_id=bob.id)


@pytest.mark.parametrize("note", [0, 6, 3.5, "4"])
def test_ac_02_6_note_invalide_refusee(note: object) -> None:
    with pytest.raises(ValidationError):
        AvisCreate(note=note)


def test_ac_02_7_reservation_absente_refusee(db: Session, bob: User) -> None:
    with pytest.raises(NotFoundError):
        AvisService(AvisRepository(db)).create(
            999, AvisCreate(note=4), current_user_id=bob.id
        )
