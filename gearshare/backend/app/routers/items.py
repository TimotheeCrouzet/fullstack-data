from decimal import Decimal

from fastapi import APIRouter, HTTPException, Path, Query, Response

from app.api.deps import CurrentUser, DbSession
from app.repositories.item import ItemRepository
from app.schemas.item import ItemCreate, ItemRead, ItemUpdate
from app.services.item import ItemService

router = APIRouter(prefix="/items", tags=["items"])

@router.get("", response_model=list[ItemRead])
def list_items(
    db: DbSession,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    q: str | None = Query(default=None, max_length=120),
    disponible: bool | None = None,
    tarif_min: Decimal | None = Query(default=None, gt=0),
    tarif_max: Decimal | None = Query(default=None, gt=0),
):
    if tarif_min is not None and tarif_max is not None and tarif_min > tarif_max:
        raise HTTPException(
            status_code=422,
            detail="Le tarif minimum doit être inférieur ou égal au tarif maximum",
        )
    return ItemService(ItemRepository(db)).list_items(
        skip=skip,
        limit=limit,
        q=q.strip() if q and q.strip() else None,
        disponible=disponible,
        tarif_min=tarif_min,
        tarif_max=tarif_max,
    )


@router.post("", response_model=ItemRead, status_code=201)
def create_item(payload: ItemCreate, db: DbSession, current_user: CurrentUser):
    return ItemService(ItemRepository(db)).create_item(
        payload, owner_id=current_user.id
    )


@router.get("/{item_id}", response_model=ItemRead)
def get_item(db: DbSession, item_id: int = Path(ge=1)):
    return ItemService(ItemRepository(db)).get_item(item_id)


@router.put("/{item_id}", response_model=ItemRead)
def replace_item(
    payload: ItemCreate,
    db: DbSession,
    current_user: CurrentUser,
    item_id: int = Path(ge=1),
):
    return ItemService(ItemRepository(db)).replace_item(
        item_id, payload, current_user_id=current_user.id
    )


@router.patch("/{item_id}", response_model=ItemRead)
def update_item(
    payload: ItemUpdate,
    db: DbSession,
    current_user: CurrentUser,
    item_id: int = Path(ge=1),
):
    return ItemService(ItemRepository(db)).update_item(
        item_id, payload, current_user_id=current_user.id
    )


@router.delete("/{item_id}", status_code=204, response_class=Response)
def delete_item(
    db: DbSession, current_user: CurrentUser, item_id: int = Path(ge=1)
):
    ItemService(ItemRepository(db)).delete_item(
        item_id, current_user_id=current_user.id
    )
