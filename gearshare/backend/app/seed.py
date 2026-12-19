"""Crée des données de démonstration GearShare sans toucher aux données existantes."""

from datetime import date, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import Avis, Item, Reservation, User

DEMO_PASSWORD = "GearShareDemo2026!"
DEMO_USERS = (
    ("alice@gearshare.local", "Alice Martin"),
    ("bilal@gearshare.local", "Bilal Laurent"),
    ("camille@gearshare.local", "Camille Robert"),
)


def seed_data(db: Session) -> None:
    users = {}
    for email, display_name in DEMO_USERS:
        user = db.scalar(select(User).where(User.email == email))
        if user is None:
            user = User(
                email=email,
                display_name=display_name,
                password_hash=hash_password(DEMO_PASSWORD),
            )
            db.add(user)
            db.flush()
        users[email] = user

    catalogue = (
        (
            "alice@gearshare.local",
            "Perceuse-visseuse",
            "Pour monter des meubles et bricoler",
            "6.50",
        ),
        (
            "bilal@gearshare.local",
            "Vélo de ville",
            "Vélo révisé, antivol inclus",
            "9.00",
        ),
        (
            "camille@gearshare.local",
            "Vidéoprojecteur",
            "Full HD, idéal pour une soirée cinéma",
            "12.00",
        ),
        (
            "alice@gearshare.local",
            "Tente deux places",
            "Légère et imperméable",
            "8.00",
        ),
    )
    items = {}
    for owner_email, title, description, price in catalogue:
        owner = users[owner_email]
        item = db.scalar(
            select(Item).where(Item.owner_id == owner.id, Item.titre == title)
        )
        if item is None:
            item = Item(
                owner_id=owner.id,
                titre=title,
                description=description,
                tarif_jour=Decimal(price),
            )
            db.add(item)
            db.flush()
        items[title] = item

    today = date.today()
    reservation_specs = (
        (
            "Perceuse-visseuse",
            "bilal@gearshare.local",
            "active",
            today + timedelta(days=2),
            today + timedelta(days=5),
        ),
        (
            "Vélo de ville",
            "camille@gearshare.local",
            "terminee",
            today - timedelta(days=10),
            today - timedelta(days=7),
        ),
    )
    reservations = {}
    for title, borrower_email, status, start, end in reservation_specs:
        item = items[title]
        borrower = users[borrower_email]
        reservation = db.scalar(
            select(Reservation)
            .where(
                Reservation.item_id == item.id,
                Reservation.borrower_id == borrower.id,
            )
            .order_by(Reservation.id)
        )
        if reservation is None:
            reservation = Reservation(
                item_id=item.id,
                borrower_id=borrower.id,
                statut=status,
                date_debut=start,
                date_fin=end,
            )
            db.add(reservation)
            db.flush()
        reservations[title] = reservation

    items["Perceuse-visseuse"].disponible = (
        reservations["Perceuse-visseuse"].statut != "active"
    )
    for title in ("Vélo de ville", "Vidéoprojecteur", "Tente deux places"):
        items[title].disponible = True

    completed = reservations["Vélo de ville"]
    if completed.statut == "terminee":
        review = db.scalar(
            select(Avis).where(Avis.reservation_id == completed.id)
        )
        if review is None:
            db.add(
                Avis(
                    reservation_id=completed.id,
                    note=5,
                    commentaire="Matériel en très bon état, échange simple et rapide.",
                )
            )
    db.commit()


def main() -> None:
    with SessionLocal() as db:
        seed_data(db)
    print("Données GearShare créées (ou déjà présentes).")
    print(
        "Comptes démo : alice@gearshare.local, bilal@gearshare.local, "
        "camille@gearshare.local"
    )
    print(f"Mot de passe des nouveaux comptes : {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
