from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Item, Reservation, User


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def get_item(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def user_exists(self, user_id: int) -> bool:
        return self.db.get(User, user_id) is not None

    def list(self, *, item_id: int | None = None, skip: int = 0, limit: int = 20) -> list[Reservation]:
        query = select(Reservation)
        if item_id is not None:
            query = query.where(Reservation.item_id == item_id)
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def has_overlap(self, item_id: int, date_debut: date, date_fin: date) -> bool:
        query = select(Reservation.id).where(
            Reservation.item_id == item_id,
            Reservation.statut == "active",
            Reservation.date_debut < date_fin,
            Reservation.date_fin > date_debut,
        )
        return self.db.scalar(query.limit(1)) is not None

    def add(self, reservation: Reservation) -> Reservation:
        self.db.add(reservation)
        self.db.flush()
        self.db.refresh(reservation)
        return reservation
