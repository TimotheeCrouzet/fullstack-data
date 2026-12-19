from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models import Item
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    def __init__(self, repository: ItemRepository) -> None:
        self.repository = repository

    def list_items(self, **filters) -> list[Item]:
        items = self.repository.list(**filters)
        reputations = self.repository.reputations([item.id for item in items])
        for item in items:
            item.note_moyenne, item.nombre_avis = reputations.get(item.id, (None, 0))
        return items

    def get_item(self, item_id: int) -> Item:
        item = self.repository.get(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} introuvable")
        item.note_moyenne, item.nombre_avis = self.repository.reputations([item_id]).get(
            item_id, (None, 0)
        )
        return item

    def create_item(self, payload: ItemCreate, *, owner_id: int) -> Item:
        return self.repository.add(Item(owner_id=owner_id, **payload.model_dump()))

    def replace_item(
        self, item_id: int, payload: ItemCreate, *, current_user_id: int
    ) -> Item:
        item = self.get_item(item_id)
        self._ensure_owner(item, current_user_id)
        for key, value in payload.model_dump().items():
            setattr(item, key, value)
        return item

    def update_item(
        self, item_id: int, payload: ItemUpdate, *, current_user_id: int
    ) -> Item:
        item = self.get_item(item_id)
        self._ensure_owner(item, current_user_id)
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(item, key, value)
        return item

    def delete_item(self, item_id: int, *, current_user_id: int) -> None:
        item = self.repository.get_for_update(item_id)
        if item is None:
            raise NotFoundError(f"Item {item_id} introuvable")
        self._ensure_owner(item, current_user_id)
        if self.repository.has_reservations(item_id):
            raise ConflictError(
                "Cet item a des réservations et ne peut pas être supprimé. "
                "Rendez-le indisponible pour le retirer des nouveaux emprunts."
            )
        self.repository.delete(item)

    @staticmethod
    def _ensure_owner(item: Item, current_user_id: int) -> None:
        if item.owner_id != current_user_id:
            raise ForbiddenError(
                "Vous n'êtes pas le propriétaire de cet item"
            )
