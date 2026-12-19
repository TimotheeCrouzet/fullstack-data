from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.core.exceptions import ForbiddenError
from app.models import Item, Reservation, User
from app.services.item import ItemService


def _mutate_item(
    client: TestClient, method: str, item_id: int, payload: dict[str, Any] | None
):
    request = getattr(client, method)
    if payload is None:
        return request(f"/items/{item_id}")
    return request(f"/items/{item_id}", json=payload)


@pytest.mark.parametrize(
    ("method", "payload", "success_status"),
    [
        (
            "put",
            {
                "titre": "Kayak",
                "description": "Deux places",
                "tarif_jour": 20,
                "disponible": False,
            },
            200,
        ),
        ("patch", {"tarif_jour": 10}, 200),
        ("delete", None, 204),
    ],
)
def test_proprietaire_peut_modifier_ou_supprimer_item(
    client_alice: TestClient,
    item_velo: Item,
    method: str,
    payload: dict[str, Any] | None,
    success_status: int,
) -> None:
    response = _mutate_item(client_alice, method, item_velo.id, payload)

    assert response.status_code == success_status


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("put", {"titre": "Kayak", "tarif_jour": 20}),
        ("patch", {"tarif_jour": 10}),
        ("delete", None),
    ],
)
def test_autre_utilisateur_ne_peut_pas_modifier_ou_supprimer_item(
    client_bob: TestClient,
    item_velo: Item,
    method: str,
    payload: dict[str, Any] | None,
) -> None:
    response = _mutate_item(client_bob, method, item_velo.id, payload)

    assert response.status_code == 403


@pytest.mark.parametrize(
    ("method", "payload"),
    [
        ("put", {"titre": "Kayak", "tarif_jour": 20}),
        ("patch", {"tarif_jour": 10}),
        ("delete", None),
    ],
)
def test_anonyme_ne_peut_pas_modifier_ou_supprimer_item(
    client: TestClient,
    item_velo: Item,
    method: str,
    payload: dict[str, Any] | None,
) -> None:
    response = _mutate_item(client, method, item_velo.id, payload)

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_creer_item_utilise_le_proprietaire_du_jeton(
    client_alice: TestClient, alice: User
) -> None:
    response = client_alice.post(
        "/items", json={"titre": "Tente", "tarif_jour": 12.5}
    )

    assert response.status_code == 201
    assert response.json()["owner_id"] == alice.id
    assert response.json()["owner"]["display_name"] == "Alice"


def test_autre_utilisateur_authentifie_peut_creer_son_item(
    client_bob: TestClient, bob: User
) -> None:
    response = client_bob.post(
        "/items", json={"titre": "Kayak", "tarif_jour": 20}
    )

    assert response.status_code == 201
    assert response.json()["owner_id"] == bob.id


def test_anonyme_ne_peut_pas_creer_item(client: TestClient) -> None:
    response = client.post("/items", json={"titre": "Vélo", "tarif_jour": 8.5})

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_un_client_ne_peut_pas_fournir_owner_id(
    client_alice: TestClient, bob: User
) -> None:
    response = client_alice.post(
        "/items",
        json={"titre": "Tente", "tarif_jour": 12.5, "owner_id": bob.id},
    )

    assert response.status_code == 422


def test_lister_filtre_par_recherche_et_disponibilite(
    client: TestClient, client_alice: TestClient
) -> None:
    for payload in [
        {"titre": "Vélo", "tarif_jour": 8.0, "disponible": True},
        {"titre": "Tente", "tarif_jour": 15.0, "disponible": False},
        {"titre": "Vélo enfant", "tarif_jour": 5.0, "disponible": True},
    ]:
        assert client_alice.post("/items", json=payload).status_code == 201

    response = client.get("/items", params={"q": "vélo", "disponible": True})

    assert response.status_code == 200
    assert {item["titre"] for item in response.json()} == {"Vélo", "Vélo enfant"}

    response = client.get("/items", params={"disponible": False})

    assert response.status_code == 200
    assert {item["titre"] for item in response.json()} == {"Tente"}


def test_ac_item_search_01_recherche_dans_description(
    client: TestClient, client_alice: TestClient
) -> None:
    response = client_alice.post(
        "/items",
        json={
            "titre": "Sac de sport",
            "description": "Pour transporter un appareil photo",
            "tarif_jour": 12,
        },
    )
    assert response.status_code == 201

    response = client.get("/items", params={"q": "appareil photo"})

    assert response.status_code == 200
    assert [item["titre"] for item in response.json()] == ["Sac de sport"]


def test_ac_item_search_02_filtre_une_fourchette_de_tarifs(
    client: TestClient, client_alice: TestClient
) -> None:
    for titre, tarif in [("Vélo", 5), ("Tente", 12), ("Kayak", 30)]:
        response = client_alice.post(
            "/items", json={"titre": titre, "tarif_jour": tarif}
        )
        assert response.status_code == 201

    response = client.get("/items", params={"tarif_min": 10, "tarif_max": 20})

    assert response.status_code == 200
    assert [item["titre"] for item in response.json()] == ["Tente"]


def test_ac_item_search_03_fourchette_invalide_renvoie_422(
    client: TestClient,
) -> None:
    response = client.get("/items", params={"tarif_min": 20, "tarif_max": 10})

    assert response.status_code == 422


def test_lire_item_inexistant_renvoie_404(client: TestClient) -> None:
    assert client.get("/items/999").status_code == 404


def test_lire_item_est_public(client: TestClient, item_velo: Item) -> None:
    response = client.get(f"/items/{item_velo.id}")

    assert response.status_code == 200
    assert response.json()["titre"] == item_velo.titre


@pytest.mark.parametrize(
    ("payload", "champ_en_erreur"),
    [
        ({"titre": "ab", "tarif_jour": 8.5}, "titre"),
        ({"titre": "Vélo", "tarif_jour": 0}, "tarif_jour"),
        ({"titre": "Vélo"}, "tarif_jour"),
        ({"titre": "Vélo", "tarif_jour": 8.5, "couleur": "rouge"}, "couleur"),
    ],
)
def test_creation_item_invalide_renvoie_422(
    client_alice: TestClient, payload: dict[str, Any], champ_en_erreur: str
) -> None:
    response = client_alice.post("/items", json=payload)

    assert response.status_code == 422
    champs = [error["loc"][-1] for error in response.json()["detail"]]
    assert champ_en_erreur in champs


def test_supprimer_item_d_un_autre_leve_acces_refuse(
    item_service: ItemService, item_velo: Item, bob: User
) -> None:
    with pytest.raises(ForbiddenError):
        item_service.delete_item(item_velo.id, current_user_id=bob.id)


def test_ac_item_management_01_suppression_refusee_si_historique(
    client_alice: TestClient,
    item_velo: Item,
    reservation_pending: Reservation,
) -> None:
    response = client_alice.delete(f"/items/{item_velo.id}")

    assert response.status_code == 409
    assert "Rendez-le indisponible" in response.json()["detail"]
