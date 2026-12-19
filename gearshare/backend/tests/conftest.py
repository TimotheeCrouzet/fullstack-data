from collections.abc import Iterator
from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.main import app
from app.models import Base, Item, Reservation, User
from app.repositories.item import ItemRepository
from app.services.item import ItemService


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    if not settings.test_database_url:
        pytest.fail("TEST_DATABASE_URL doit désigner la base PostgreSQL de test")
    url = make_url(settings.test_database_url)
    if url.database != "gearshare_test":
        pytest.fail("La suite refuse de modifier une base autre que gearshare_test")

    engine = create_engine(url)
    try:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        yield engine
    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Iterator[Session]:
    connection = engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection, autoflush=False, autocommit=False)()
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db: Session) -> Iterator[TestClient]:
    app.dependency_overrides[get_db] = lambda: db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def alice(db: Session) -> User:
    user = User(email="alice@esiee.fr", display_name="Alice", password_hash="x")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def bob(db: Session) -> User:
    user = User(email="bob@esiee.fr", display_name="Bob", password_hash="x")
    db.add(user)
    db.flush()
    return user


@pytest.fixture
def carol(db: Session) -> User:
    user = User(email="carol@esiee.fr", display_name="Carol", password_hash="x")
    db.add(user)
    db.flush()
    return user


def _bearer(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def client_alice(client: TestClient, alice: User) -> TestClient:
    return TestClient(app, headers=_bearer(alice))


@pytest.fixture
def client_bob(client: TestClient, bob: User) -> TestClient:
    return TestClient(app, headers=_bearer(bob))


@pytest.fixture
def client_carol(client: TestClient, carol: User) -> TestClient:
    return TestClient(app, headers=_bearer(carol))


@pytest.fixture
def item_velo(db: Session, alice: User) -> Item:
    item = Item(
        owner_id=alice.id,
        titre="Vélo de ville",
        description="Trois vitesses",
        tarif_jour=Decimal("8.50"),
    )
    db.add(item)
    db.flush()
    return item


@pytest.fixture
def reservation_active(db: Session, item_velo: Item, bob: User) -> Reservation:
    reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=bob.id,
        date_debut=date(2099, 9, 1),
        date_fin=date(2099, 9, 5),
        statut="active",
    )
    db.add(reservation)
    db.flush()
    return reservation


@pytest.fixture
def reservation_pending(db: Session, item_velo: Item, bob: User) -> Reservation:
    reservation = Reservation(
        item_id=item_velo.id,
        borrower_id=bob.id,
        date_debut=date(2099, 10, 1),
        date_fin=date(2099, 10, 5),
        statut="en_attente",
    )
    db.add(reservation)
    db.flush()
    return reservation


@pytest.fixture
def item_service(db: Session) -> ItemService:
    return ItemService(ItemRepository(db))
