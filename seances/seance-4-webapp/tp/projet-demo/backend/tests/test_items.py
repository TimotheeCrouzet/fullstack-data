from typing import Any

import pytest
from fastapi.testclient import TestClient


def test_creer_item_retourne_item_avec_id(client: TestClient) -> None:
    response = client.post("/items", json={"titre": "Tente", "tarif_jour": 12.5})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "titre": "Tente",
        "description": None,
        "tarif_jour": 12.5,
        "disponible": True,
    }


def test_lister_filtre_recherche_disponibilite_et_pagination(
    client: TestClient, storage: Any
) -> None:
    storage.items.update(
        {
            1: {"id": 1, "titre": "Vélo", "description": None, "tarif_jour": 8.0, "disponible": True},
            2: {"id": 2, "titre": "Tente", "description": None, "tarif_jour": 15.0, "disponible": False},
            3: {"id": 3, "titre": "Vélo enfant", "description": None, "tarif_jour": 5.0, "disponible": True},
        }
    )

    response = client.get("/items", params={"q": "vélo", "disponible": True, "skip": 1, "limit": 1})

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [3]


def test_lire_item_inexistant_renvoie_404(client: TestClient) -> None:
    response = client.get("/items/999")

    assert response.status_code == 404


def test_put_remplace_toutes_les_valeurs(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.put(
        f"/items/{item_velo['id']}",
        json={"titre": "Kayak", "description": "Deux places", "tarif_jour": 20, "disponible": False},
    )

    assert response.status_code == 200
    assert response.json()["titre"] == "Kayak"
    assert response.json()["disponible"] is False


def test_patch_ne_modifie_que_les_champs_fournis(client: TestClient, item_velo: dict[str, Any]) -> None:
    response = client.patch(f"/items/{item_velo['id']}", json={"tarif_jour": 10})

    assert response.status_code == 200
    assert response.json()["tarif_jour"] == 10
    assert response.json()["titre"] == "Vélo de ville"


def test_supprimer_item_puis_le_lire_renvoie_404(client: TestClient, item_velo: dict[str, Any]) -> None:
    delete_response = client.delete(f"/items/{item_velo['id']}")

    assert delete_response.status_code == 204
    assert client.get(f"/items/{item_velo['id']}").status_code == 404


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
    client: TestClient, payload: dict[str, Any], champ_en_erreur: str
) -> None:
    response = client.post("/items", json=payload)

    assert response.status_code == 422
    champs = [error["loc"][-1] for error in response.json()["detail"]]
    assert champ_en_erreur in champs
