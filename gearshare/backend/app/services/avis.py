from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models import Avis
from app.repositories.avis import AvisRepository
from app.schemas.avis import AvisCreate


class AvisService:
    def __init__(self, repository: AvisRepository) -> None:
        self.repository = repository

    def create(
        self, reservation_id: int, payload: AvisCreate, *, current_user_id: int
    ) -> Avis:
        reservation = self.repository.get_reservation(reservation_id)
        if reservation is None:
            raise NotFoundError(f"Reservation {reservation_id} introuvable")
        if reservation.borrower_id != current_user_id:
            raise ForbiddenError("Seul l'emprunteur peut laisser un avis")
        if reservation.statut != "terminee":
            raise ConflictError("Un avis est possible seulement après la clôture du prêt")
        if self.repository.get_for_reservation(reservation_id) is not None:
            raise ConflictError("Cette réservation possède déjà un avis")
        return self.repository.add(
            Avis(reservation_id=reservation_id, **payload.model_dump())
        )
