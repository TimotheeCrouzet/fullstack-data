from fastapi import APIRouter, Path, Query

from app.api.deps import DbSession
from app.repositories.reservation import ReservationRepository
from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate
from app.services.reservation import ReservationService

router = APIRouter(prefix="/reservations", tags=["reservations"])

@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(payload: ReservationCreate, db: DbSession):
    return ReservationService(ReservationRepository(db)).create(payload)


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    db: DbSession,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return ReservationService(ReservationRepository(db)).list(
        item_id=item_id, skip=skip, limit=limit
    )


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(db: DbSession, reservation_id: int = Path(ge=1)):
    return ReservationService(ReservationRepository(db)).get(reservation_id)


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    payload: ReservationUpdate, db: DbSession, reservation_id: int = Path(ge=1)
):
    return ReservationService(ReservationRepository(db)).update(reservation_id, payload)
