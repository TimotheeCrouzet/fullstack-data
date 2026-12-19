from fastapi.testclient import TestClient
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.core.security import create_refresh_token, hash_refresh_token
from app.models import RefreshToken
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


def test_refresh_renouvelle_et_invalide_le_jeton_precedent(
    client: TestClient, db: Session, alice: User
) -> None:
    refresh_token = create_refresh_token()
    db.add(
        RefreshToken(
            token_hash=hash_refresh_token(refresh_token),
            user_id=alice.id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=1),
        )
    )
    db.flush()

    first = client.post("/auth/refresh", json={"refresh_token": refresh_token})
    reused = client.post("/auth/refresh", json={"refresh_token": refresh_token})

    assert first.status_code == 200
    assert first.json()["access_token"]
    assert first.json()["refresh_token"] != refresh_token
    assert reused.status_code == 401


def test_logout_invalide_le_jeton_de_renouvellement(
    client: TestClient, db: Session, alice: User
) -> None:
    refresh_token = create_refresh_token()
    db.add(
        RefreshToken(
            token_hash=hash_refresh_token(refresh_token),
            user_id=alice.id,
            expires_at=datetime.now(timezone.utc) + timedelta(days=1),
        )
    )
    db.flush()

    response = client.post("/auth/logout", json={"refresh_token": refresh_token})
    renewed = client.post("/auth/refresh", json={"refresh_token": refresh_token})

    assert response.status_code == 204
    assert renewed.status_code == 401
