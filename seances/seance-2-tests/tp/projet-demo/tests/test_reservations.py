from typing import Any

from fastapi.testclient import TestClient


def test_creer_reservation_est_active(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.post(
        "/reservations",
        json={"item_id": item_velo["id"], "date_debut": "2026-09-01", "date_fin": "2026-09-05"},
    )

    assert response.status_code == 201
    assert response.json()["statut"] == "active"


def test_lister_reservations_filtre_par_item(
    client: TestClient, item_velo: dict[str, Any]
) -> None:
    client.post(
        "/reservations",
        json={"item_id": item_velo["id"], "date_debut": "2026-09-01", "date_fin": "2026-09-05"},
    )
    client.post(
        "/reservations",
        json={"item_id": 999, "date_debut": "2026-10-01", "date_fin": "2026-10-05"},
    )

    response = client.get("/reservations", params={"item_id": item_velo["id"]})

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["item_id"] == item_velo["id"]


def test_annuler_reservation_change_son_statut(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    response = client.post(f"/reservations/{reservation_active['id']}/annuler")

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_annuler_une_reservation_deja_annulee_renvoie_409(
    client: TestClient, reservation_active: dict[str, Any]
) -> None:
    reservation_id = reservation_active["id"]
    client.post(f"/reservations/{reservation_id}/annuler")

    response = client.post(f"/reservations/{reservation_id}/annuler")

    assert response.status_code == 409
    assert client.get(f"/reservations/{reservation_id}").json()["statut"] == "annulee"


def test_reservation_inexistante_renvoie_404(client: TestClient) -> None:
    assert client.get("/reservations/999").status_code == 404
    assert client.post("/reservations/999/annuler").status_code == 404


def test_dates_incoherentes_renvoient_422(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.post(
        "/reservations",
        json={"item_id": item_velo["id"], "date_debut": "2026-09-05", "date_fin": "2026-09-01"},
    )

    assert response.status_code == 422
