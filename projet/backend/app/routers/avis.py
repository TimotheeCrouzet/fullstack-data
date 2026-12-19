from fastapi import APIRouter, Path

from app.api.deps import CurrentUser, DbSession
from app.repositories.avis import AvisRepository
from app.schemas.avis import AvisCreate, AvisRead
from app.services.avis import AvisService

router = APIRouter(tags=["avis"])


@router.post(
    "/reservations/{reservation_id}/avis", response_model=AvisRead, status_code=201
)
def create_avis(
    payload: AvisCreate,
    db: DbSession,
    current_user: CurrentUser,
    reservation_id: int = Path(ge=1),
):
    return AvisService(AvisRepository(db)).create(
        reservation_id, payload, current_user_id=current_user.id
    )
