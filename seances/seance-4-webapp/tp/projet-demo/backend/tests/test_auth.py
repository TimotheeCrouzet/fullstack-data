from fastapi.testclient import TestClient

from app.models import User


def test_auth_me_renvoie_utilisateur_connecte(
    client_alice: TestClient, alice: User
) -> None:
    response = client_alice.get("/auth/me")

    assert response.status_code == 200
    assert response.json() == {
        "id": alice.id,
        "email": "alice@esiee.fr",
        "display_name": "Alice",
    }


def test_auth_me_refuse_un_anonyme(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_login_utilisateur_inconnu_et_mauvais_mot_de_passe_meme_reponse(
    client: TestClient, alice: User
) -> None:
    mauvais_mot_de_passe = client.post(
        "/auth/login",
        data={"username": alice.email, "password": "mauvais-mot-de-passe"},
    )
    email_inconnu = client.post(
        "/auth/login",
        data={"username": "inconnu@esiee.fr", "password": "mauvais-mot-de-passe"},
    )

    assert mauvais_mot_de_passe.status_code == 401
    assert email_inconnu.status_code == 401
    assert mauvais_mot_de_passe.json() == email_inconnu.json()
    assert mauvais_mot_de_passe.json() == {
        "detail": "Email ou mot de passe incorrect"
    }
