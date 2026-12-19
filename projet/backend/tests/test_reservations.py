from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.models import Item, Reservation, User


def test_creation_reservation_utilise_emprunteur_du_jeton(
    client_bob: TestClient, item_velo: Item, bob: User
) -> None:
    response = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo.id,
            "date_debut": "2099-10-01",
            "date_fin": "2099-10-05",
        },
    )

    assert response.status_code == 201
    assert response.json()["statut"] == "active"
    assert response.json()["borrower_id"] == bob.id


def test_un_client_ne_peut_pas_fournir_borrower_id(
    client_bob: TestClient, item_velo: Item, alice: User
) -> None:
    response = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo.id,
            "borrower_id": alice.id,
            "date_debut": "2099-10-01",
            "date_fin": "2099-10-05",
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [
        ("get", "/reservations", None),
        ("get", "/reservations/{id}", None),
        (
            "post",
            "/reservations",
            {"item_id": 1, "date_debut": "2099-10-01", "date_fin": "2099-10-05"},
        ),
        ("patch", "/reservations/{id}", {"statut": "annulee"}),
    ],
)
def test_routes_reservation_refusent_un_anonyme(
    client: TestClient,
    item_velo: Item,
    reservation_active: Reservation,
    method: str,
    path: str,
    body: dict[str, object] | None,
) -> None:
    path = path.format(id=reservation_active.id)
    request = getattr(client, method)
    if method == "post" and body is not None:
        body = {**body, "item_id": item_velo.id}
    response = request(path, json=body) if body is not None else request(path)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_lister_reservations_filtre_par_item(
    client_alice: TestClient, item_velo: Item, reservation_active: Reservation
) -> None:
    response = client_alice.get("/reservations", params={"item_id": item_velo.id})

    assert response.status_code == 200
    assert [row["id"] for row in response.json()] == [reservation_active.id]


def test_utilisateur_authentifie_peut_lire_une_reservation(
    client_carol: TestClient, reservation_active: Reservation
) -> None:
    response = client_carol.get(f"/reservations/{reservation_active.id}")

    assert response.status_code == 200


def test_emprunteur_peut_annuler_reservation(
    client_bob: TestClient, reservation_active: Reservation
) -> None:
    response = client_bob.patch(
        f"/reservations/{reservation_active.id}", json={"statut": "annulee"}
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_proprietaire_item_peut_annuler_reservation(
    client_alice: TestClient, reservation_active: Reservation
) -> None:
    response = client_alice.patch(
        f"/reservations/{reservation_active.id}", json={"statut": "annulee"}
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_autre_utilisateur_ne_peut_pas_annuler_reservation(
    client_carol: TestClient, reservation_active: Reservation
) -> None:
    response = client_carol.patch(
        f"/reservations/{reservation_active.id}", json={"statut": "annulee"}
    )

    assert response.status_code == 403


def test_annuler_reservation_deja_annulee_renvoie_409(
    client_bob: TestClient, reservation_active: Reservation
) -> None:
    path = f"/reservations/{reservation_active.id}"
    assert client_bob.patch(path, json={"statut": "annulee"}).status_code == 200

    response = client_bob.patch(path, json={"statut": "annulee"})

    assert response.status_code == 409


def test_reservation_inexistante_renvoie_404(client_alice: TestClient) -> None:
    assert client_alice.get("/reservations/999").status_code == 404
    assert client_alice.patch(
        "/reservations/999", json={"statut": "annulee"}
    ).status_code == 404


def test_dates_incoherentes_renvoient_422(
    client_bob: TestClient, item_velo: Item
) -> None:
    response = client_bob.post(
        "/reservations",
        json={
            "item_id": item_velo.id,
            "date_debut": date(2099, 10, 5).isoformat(),
            "date_fin": date(2099, 10, 1).isoformat(),
        },
    )

    assert response.status_code == 422


def test_chevauchement_reservation_renvoie_409(
    client_alice: TestClient, item_velo: Item, reservation_active: Reservation
) -> None:
    response = client_alice.post(
        "/reservations",
        json={
            "item_id": item_velo.id,
            "date_debut": "2099-09-03",
            "date_fin": "2099-09-06",
        },
    )

    assert response.status_code == 409


def test_ac_01_1_preteur_cloture_reservation_active(
    client_alice: TestClient, reservation_active: Reservation
) -> None:
    response = client_alice.post(f"/reservations/{reservation_active.id}/complete")

    assert response.status_code == 200
    assert response.json()["statut"] == "terminee"


def test_ac_01_2_anonyme_ne_peut_pas_cloturer(
    client: TestClient, reservation_active: Reservation
) -> None:
    response = client.post(f"/reservations/{reservation_active.id}/complete")

    assert response.status_code == 401


def test_ac_01_3_autre_utilisateur_ne_peut_pas_cloturer(
    client_carol: TestClient, reservation_active: Reservation
) -> None:
    response = client_carol.post(f"/reservations/{reservation_active.id}/complete")

    assert response.status_code == 403


def test_ac_01_4_reservation_absente_ne_peut_pas_etre_cloturee(
    client_alice: TestClient,
) -> None:
    response = client_alice.post("/reservations/999/complete")

    assert response.status_code == 404


@pytest.mark.parametrize("statut_final", ["annulee", "terminee"])
def test_ac_01_5_seule_reservation_active_peut_etre_cloturee(
    client_alice: TestClient,
    client_bob: TestClient,
    reservation_active: Reservation,
    statut_final: str,
) -> None:
    if statut_final == "annulee":
        assert client_bob.patch(
            f"/reservations/{reservation_active.id}", json={"statut": "annulee"}
        ).status_code == 200
    else:
        reservation_active.statut = statut_final

    response = client_alice.post(f"/reservations/{reservation_active.id}/complete")

    assert response.status_code == 409
