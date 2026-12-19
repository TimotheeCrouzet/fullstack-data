from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select
from sqlalchemy.orm import sessionmaker

from app.core.exceptions import ConflictError
from app.models import Item, Reservation, User
from app.repositories.reservation import ReservationRepository
from app.services.reservation import ReservationService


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
    assert response.json()["statut"] == "en_attente"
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
        ("post", "/reservations/{id}/accept", None),
        ("post", "/reservations/{id}/reject", None),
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


def test_demande_en_attente_visible_au_preteur_et_a_emprunteur(
    client_alice: TestClient,
    client_bob: TestClient,
    reservation_pending: Reservation,
) -> None:
    path = f"/reservations/{reservation_pending.id}"

    assert client_alice.get(path).status_code == 200
    assert client_bob.get(path).status_code == 200


@pytest.mark.parametrize("statut", ["en_attente", "refusee"])
def test_demande_non_confirmee_invisible_aux_autres_utilisateurs(
    client_carol: TestClient,
    item_velo: Item,
    db,
    reservation_pending: Reservation,
    statut: str,
) -> None:
    reservation_pending.statut = statut
    db.flush()
    response = client_carol.get(f"/reservations/{reservation_pending.id}")
    listed = client_carol.get("/reservations", params={"item_id": item_velo.id})

    assert response.status_code == 404
    assert listed.status_code == 200
    assert reservation_pending.id not in [row["id"] for row in listed.json()]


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


def test_demande_en_attente_chevauchante_est_creee_mais_ne_peut_pas_etre_acceptee(
    client_alice: TestClient,
    client_carol: TestClient,
    item_velo: Item,
    reservation_active: Reservation,
) -> None:
    response = client_carol.post(
        "/reservations",
        json={
            "item_id": item_velo.id,
            "date_debut": "2099-09-03",
            "date_fin": "2099-09-06",
        },
    )

    assert response.status_code == 201
    assert response.json()["statut"] == "en_attente"

    accept = client_alice.post(f"/reservations/{response.json()['id']}/accept")

    assert accept.status_code == 409
    assert client_alice.get(f"/reservations/{response.json()['id']}").json()[
        "statut"
    ] == "en_attente"


def test_ac_04_1_proprietaire_peut_accepter_une_demande_sans_chevauchement(
    client_alice: TestClient, reservation_pending: Reservation
) -> None:
    response = client_alice.post(f"/reservations/{reservation_pending.id}/accept")

    assert response.status_code == 200
    assert response.json()["statut"] == "active"


def test_ac_04_2_proprietaire_peut_refuser_une_demande(
    client_alice: TestClient, reservation_pending: Reservation
) -> None:
    response = client_alice.post(f"/reservations/{reservation_pending.id}/reject")

    assert response.status_code == 200
    assert response.json()["statut"] == "refusee"


def test_ac_04_3_seul_le_proprietaire_peut_decider(
    client_bob: TestClient, client_carol: TestClient, reservation_pending: Reservation
) -> None:
    path = f"/reservations/{reservation_pending.id}"

    assert client_bob.post(f"{path}/accept").status_code == 403
    assert client_carol.post(f"{path}/reject").status_code == 403


def test_ac_04_4_emprunteur_peut_annuler_sa_demande_en_attente(
    client_bob: TestClient, reservation_pending: Reservation
) -> None:
    response = client_bob.patch(
        f"/reservations/{reservation_pending.id}", json={"statut": "annulee"}
    )

    assert response.status_code == 200
    assert response.json()["statut"] == "annulee"


def test_seul_emprunteur_peut_annuler_une_demande_en_attente(
    client_alice: TestClient,
    client_carol: TestClient,
    reservation_pending: Reservation,
) -> None:
    path = f"/reservations/{reservation_pending.id}"

    assert client_alice.patch(path, json={"statut": "annulee"}).status_code == 403
    assert client_carol.patch(path, json={"statut": "annulee"}).status_code == 403


@pytest.mark.parametrize("action", ["accept", "reject"])
def test_ac_04_5_demande_traitee_ne_peut_pas_etre_traitee_a_nouveau(
    client_alice: TestClient, reservation_pending: Reservation, action: str
) -> None:
    path = f"/reservations/{reservation_pending.id}"
    first_action = "reject" if action == "accept" else "accept"
    assert client_alice.post(f"{path}/{first_action}").status_code == 200

    response = client_alice.post(f"{path}/{action}")

    assert response.status_code == 409


def test_ac_04_6_demande_inexistante_ne_peut_pas_etre_acceptee(
    client_alice: TestClient,
) -> None:
    assert client_alice.post("/reservations/999/accept").status_code == 404
    assert client_alice.post("/reservations/999/reject").status_code == 404


def test_acceptations_concurrentes_ne_peuvent_pas_chevaucher(engine) -> None:
    sessions = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    gate = Barrier(2)
    with sessions() as db:
        owner = User(
            email="owner-race@gearshare.local",
            display_name="Propriétaire",
            password_hash="x",
        )
        borrower_a = User(
            email="borrower-a-race@gearshare.local",
            display_name="Emprunteur A",
            password_hash="x",
        )
        borrower_b = User(
            email="borrower-b-race@gearshare.local",
            display_name="Emprunteur B",
            password_hash="x",
        )
        db.add_all([owner, borrower_a, borrower_b])
        db.flush()
        item = Item(
            owner_id=owner.id,
            titre="Objet concurrent",
            tarif_jour=Decimal("10.00"),
        )
        db.add(item)
        db.flush()
        reservations = [
            Reservation(
                item_id=item.id,
                borrower_id=borrower.id,
                date_debut=date(2099, 11, 1),
                date_fin=date(2099, 11, 5),
                statut="en_attente",
            )
            for borrower in (borrower_a, borrower_b)
        ]
        db.add_all(reservations)
        db.commit()
        owner_id = owner.id
        item_id = item.id
        borrower_ids = [borrower_a.id, borrower_b.id]
        reservation_ids = [reservation.id for reservation in reservations]

    def accept(reservation_id: int) -> str:
        gate.wait(timeout=10)
        with sessions() as db:
            try:
                ReservationService(ReservationRepository(db)).accept(
                    reservation_id, current_user_id=owner_id
                )
                db.commit()
                return "accepted"
            except ConflictError:
                db.rollback()
                return "conflict"

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(accept, reservation_ids))

    assert sorted(outcomes) == ["accepted", "conflict"]
    with sessions() as db:
        statuses = list(
            db.scalars(
                select(Reservation.statut).where(Reservation.id.in_(reservation_ids))
            )
        )
    assert sorted(statuses) == ["active", "en_attente"]

    with sessions() as db:
        db.execute(delete(Reservation).where(Reservation.item_id == item_id))
        db.execute(delete(Item).where(Item.id == item_id))
        db.execute(delete(User).where(User.id.in_([owner_id, *borrower_ids])))
        db.commit()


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
