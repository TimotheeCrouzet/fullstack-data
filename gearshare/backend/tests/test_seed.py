from sqlalchemy import func, select

from app.core.security import verify_password
from app.models import Avis, Item, Reservation, User
from app.seed import DEMO_PASSWORD, DEMO_USERS, seed_data


def test_ac_seed_startup_cree_un_catalogue_rejouable(db):
    seed_data(db)
    seed_data(db)

    assert db.scalar(
        select(func.count(User.id)).where(
            User.email.in_(email for email, _ in DEMO_USERS)
        )
    ) == 3
    assert db.scalar(select(func.count(Item.id))) == 4
    assert db.scalar(select(func.count(Reservation.id))) == 2
    assert db.scalar(select(func.count(Avis.id))) == 1

    alice = db.scalar(select(User).where(User.email == DEMO_USERS[0][0]))
    assert alice is not None
    assert verify_password(DEMO_PASSWORD, alice.password_hash)

    active_item = db.scalar(
        select(Item).where(Item.titre == "Perceuse-visseuse")
    )
    assert active_item is not None and not active_item.disponible
