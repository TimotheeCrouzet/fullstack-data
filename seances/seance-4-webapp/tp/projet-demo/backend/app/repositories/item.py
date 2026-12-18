from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models import Avis, Item, Reservation


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def reputations(self, item_ids: list[int]) -> dict[int, tuple[float, int]]:
        if not item_ids:
            return {}
        rows = self.db.execute(
            select(Reservation.item_id, func.avg(Avis.note), func.count(Avis.id))
            .join(Avis, Avis.reservation_id == Reservation.id)
            .where(Reservation.item_id.in_(item_ids))
            .group_by(Reservation.item_id)
        )
        return {item_id: (round(float(avg), 2), count) for item_id, avg, count in rows}

    def list(
        self,
        *,
        skip: int = 0,
        limit: int = 20,
        q: str | None = None,
        disponible: bool | None = None,
    ) -> list[Item]:
        query = select(Item).options(joinedload(Item.owner))
        if q:
            query = query.where(Item.titre.ilike("%" + q + "%"))
        if disponible is not None:
            query = query.where(Item.disponible.is_(disponible))
        return list(self.db.scalars(query.offset(skip).limit(limit)))

    def add(self, item: Item) -> Item:
        self.db.add(item)
        self.db.flush()
        self.db.refresh(item)
        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
