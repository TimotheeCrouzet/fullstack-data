from sqlalchemy import inspect
from datetime import date

from sqlalchemy.orm import Session
import pytest

from app.models import Item, Reservation, User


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


def test_ac_03_1_annonce_affiche_moyenne_et_nombre_avis(
    client_bob, client_carol, client, db: Session, item_velo: Item,
    reservation_active: Reservation, carol: User
) -> None:
    reservation_active.statut = "terminee"
    second = Reservation(
        item_id=item_velo.id,
        borrower_id=carol.id,
        date_debut=date(2099, 10, 1),
        date_fin=date(2099, 10, 5),
        statut="terminee",
    )
    db.add(second)
    db.flush()
    assert client_bob.post(
        f"/reservations/{reservation_active.id}/avis", json={"note": 4}
    ).status_code == 201
    assert client_carol.post(
        f"/reservations/{second.id}/avis", json={"note": 5}
    ).status_code == 201

    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["note_moyenne"] == 4.5
    assert response.json()["nombre_avis"] == 2


def test_ac_03_2_annonce_sans_avis_affiche_zero(
    client, item_velo: Item
) -> None:
    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["note_moyenne"] is None
    assert response.json()["nombre_avis"] == 0
