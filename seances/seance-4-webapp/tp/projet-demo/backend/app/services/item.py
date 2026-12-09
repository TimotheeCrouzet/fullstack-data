from app.core.exceptions import NotFoundError
from app.models import Item
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self.repository = repository

    def list_items(self, **filters) -> list[Item]:
        return self.repository.list(**filters)

    def get_item(self, item_id: int) -> Item:
        item = self.repository.get(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} introuvable")
        return item

    def create_item(self, payload: ItemCreate) -> Item:
        self._ensure_owner(payload.owner_id)
        return self.repository.add(Item(**payload.model_dump()))

    def replace_item(self, item_id: int, payload: ItemCreate) -> Item:
        item = self.get_item(item_id)
        self._ensure_owner(payload.owner_id)
        for key, value in payload.model_dump().items():
            setattr(item, key, value)
        return item

    def update_item(self, item_id: int, payload: ItemUpdate) -> Item:
        item = self.get_item(item_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        return item

    def delete_item(self, item_id: int) -> None:
        self.repository.delete(self.get_item(item_id))

    def _ensure_owner(self, owner_id: int) -> None:
        if not self.repository.user_exists(owner_id):
            raise NotFoundError(f"Utilisateur {owner_id} introuvable")
