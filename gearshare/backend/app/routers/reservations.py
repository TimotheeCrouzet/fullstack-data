from fastapi import APIRouter, Path, Query

from app.api.deps import CurrentUser, DbSession
from app.repositories.reservation import ReservationRepository
from app.schemas.reservation import ReservationCreate, ReservationRead, ReservationUpdate
from app.services.reservation import ReservationService

router = APIRouter(prefix="/reservations", tags=["reservations"])

@router.post("", response_model=ReservationRead, status_code=201)
def create_reservation(
    payload: ReservationCreate, db: DbSession, current_user: CurrentUser
):
    return ReservationService(ReservationRepository(db)).create(
        payload, borrower_id=current_user.id
    )


@router.get("", response_model=list[ReservationRead])
def list_reservations(
    db: DbSession,
    current_user: CurrentUser,
    item_id: int | None = Query(default=None, ge=1),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
):
    return ReservationService(ReservationRepository(db)).list(
        current_user_id=current_user.id, item_id=item_id, skip=skip, limit=limit
    )


@router.get("/{reservation_id}", response_model=ReservationRead)
def get_reservation(
    db: DbSession, current_user: CurrentUser, reservation_id: int = Path(ge=1)
):
    return ReservationService(ReservationRepository(db)).get_visible(
        reservation_id, current_user_id=current_user.id
    )


@router.post("/{reservation_id}/accept", response_model=ReservationRead)
def accept_reservation(
    db: DbSession,
    current_user: CurrentUser,
    reservation_id: int = Path(ge=1),
):
    return ReservationService(ReservationRepository(db)).accept(
        reservation_id, current_user_id=current_user.id
    )


@router.post("/{reservation_id}/reject", response_model=ReservationRead)
def reject_reservation(
    db: DbSession,
    current_user: CurrentUser,
    reservation_id: int = Path(ge=1),
):
    return ReservationService(ReservationRepository(db)).reject(
        reservation_id, current_user_id=current_user.id
    )


@router.patch("/{reservation_id}", response_model=ReservationRead)
def update_reservation(
    payload: ReservationUpdate,
    db: DbSession,
    current_user: CurrentUser,
    reservation_id: int = Path(ge=1),
):
    return ReservationService(ReservationRepository(db)).update(
        reservation_id, payload, current_user_id=current_user.id
    )


@router.post("/{reservation_id}/complete", response_model=ReservationRead)
def complete_reservation(
    db: DbSession,
    current_user: CurrentUser,
    reservation_id: int = Path(ge=1),
):
    return ReservationService(ReservationRepository(db)).complete(
        reservation_id, current_user_id=current_user.id
    )
