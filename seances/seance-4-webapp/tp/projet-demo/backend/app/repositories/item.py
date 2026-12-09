from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models import Item, User


class ItemRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, item_id: int) -> Item | None:
        return self.db.get(Item, item_id)

    def user_exists(self, user_id: int) -> bool:
        return self.db.get(User, user_id) is not None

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
