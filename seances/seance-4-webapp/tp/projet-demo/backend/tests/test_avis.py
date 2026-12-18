from sqlalchemy import inspect
from sqlalchemy.orm import Session
import pytest

from app.models import Reservation


def test_contraintes_avis_sont_installees(db: Session) -> None:
    inspector = inspect(db.get_bind())

    assert {row["name"] for row in inspector.get_unique_constraints("avis")} == {
        "uq_avis_reservation_id"
    }
    assert {row["name"] for row in inspector.get_check_constraints("avis")} == {
        "ck_avis_note_entre_1_et_5"
    }


@pytest.mark.parametrize("commentaire", ["Très bon prêt", None])
def test_ac_02_1_emprunteur_ajoute_avis_pret_termine(
    client_bob, reservation_active: Reservation, commentaire: str | None
) -> None:
    reservation_active.statut = "terminee"

    response = client_bob.post(
        f"/reservations/{reservation_active.id}/avis",
        json={"note": 5, "commentaire": commentaire},
    )

    assert response.status_code == 201
    assert response.json()["reservation_id"] == reservation_active.id
    assert response.json()["note"] == 5
    assert response.json()["commentaire"] == commentaire


def test_ac_02_3_seul_emprunteur_peut_laisser_avis(
    client_alice, reservation_active: Reservation
) -> None:
    reservation_active.statut = "terminee"

    response = client_alice.post(
        f"/reservations/{reservation_active.id}/avis", json={"note": 4}
    )

    assert response.status_code == 403


def test_ac_02_4_avis_refuse_si_pret_non_termine(
    client_bob, reservation_active: Reservation
) -> None:
    response = client_bob.post(
        f"/reservations/{reservation_active.id}/avis", json={"note": 4}
    )

    assert response.status_code == 409


def test_ac_02_5_un_seul_avis_par_reservation(
    client_bob, reservation_active: Reservation
) -> None:
    reservation_active.statut = "terminee"
    path = f"/reservations/{reservation_active.id}/avis"
    assert client_bob.post(path, json={"note": 4}).status_code == 201

    response = client_bob.post(path, json={"note": 5})

    assert response.status_code == 409


@pytest.mark.parametrize("note", [0, 6, 3.5, "4"])
def test_ac_02_6_note_invalide_refusee(
    client_bob, reservation_active: Reservation, note: object
) -> None:
    reservation_active.statut = "terminee"
    response = client_bob.post(
        f"/reservations/{reservation_active.id}/avis", json={"note": note}
    )

    assert response.status_code == 422


def test_ac_02_7_reservation_absente_refusee(client_bob) -> None:
    response = client_bob.post("/reservations/999/avis", json={"note": 4})

    assert response.status_code == 404


def test_ac_02_2_anonyme_ne_peut_pas_laisser_avis(
    client, reservation_active: Reservation
) -> None:
    response = client.post(
        f"/reservations/{reservation_active.id}/avis", json={"note": 4}
    )

    assert response.status_code == 401
