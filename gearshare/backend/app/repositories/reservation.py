from datetime import date

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Item, Reservation


class ReservationRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def get_for_update(self, reservation_id: int) -> Reservation | None:
        self.db.flush()
        query = (
            select(Reservation)
            .where(Reservation.id == reservation_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.db.scalar(query)

    def get_item(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def lock_item(self, item_id: int) -> Item | None:
        self.db.flush()
        query = (
            select(Item)
            .where(Item.id == item_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return self.db.scalar(query)

    def list(
        self,
        *,
        current_user_id: int,
        item_id: int | None = None,
        skip: int = 0,
        limit: int = 20,
    ) -> list[Reservation]:
        query = select(Reservation)
        query = query.join(Reservation.item).where(
            or_(
                Reservation.statut.notin_(("en_attente", "refusee")),
                Reservation.borrower_id == current_user_id,
                Item.owner_id == current_user_id,
            )
        )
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
