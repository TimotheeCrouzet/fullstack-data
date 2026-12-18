from app.core.exceptions import ConflictError, ForbiddenError, NotFoundError
from app.models import Reservation
from app.repositories.reservation import ReservationRepository
from app.schemas.reservation import ReservationCreate, ReservationUpdate


class ReservationService:
    def __init__(self, repository: ReservationRepository) -> None:
        self.repository = repository

    def create(self, payload: ReservationCreate, *, borrower_id: int) -> Reservation:
        item = self.repository.get_item(payload.item_id)
        if item is None:
            raise NotFoundError(f"Item {payload.item_id} introuvable")
        if not item.disponible:
            raise ConflictError("Cet item n'est pas disponible")
        if self.repository.has_overlap(payload.item_id, payload.date_debut, payload.date_fin):
            raise ConflictError("Le créneau demandé chevauche une réservation active")
        return self.repository.add(
            Reservation(**payload.model_dump(), borrower_id=borrower_id)
        )

    def list(self, **filters) -> list[Reservation]:
        return self.repository.list(**filters)

    def get(self, reservation_id: int) -> Reservation:
        reservation = self.repository.get(reservation_id)
        if reservation is None:
            raise NotFoundError(f"Reservation {reservation_id} introuvable")
        return reservation

    def update(
        self,
        reservation_id: int,
        payload: ReservationUpdate,
        *,
        current_user_id: int,
    ) -> Reservation:
        reservation = self.get(reservation_id)
        if (
            reservation.borrower_id != current_user_id
            and reservation.item.owner_id != current_user_id
        ):
            raise ForbiddenError(
                "Vous n'êtes pas autorisé à annuler cette réservation"
            )
        if reservation.statut != "active":
            raise ConflictError("Seule une réservation active peut être annulée")
        reservation.statut = payload.statut
        return reservation

    def complete(self, reservation_id: int, *, current_user_id: int) -> Reservation:
        reservation = self.get(reservation_id)
        if reservation.item.owner_id != current_user_id:
            raise ForbiddenError("Seul le propriétaire peut clôturer ce prêt")
        if reservation.statut != "active":
            raise ConflictError("Seule une réservation active peut être clôturée")
        reservation.statut = "terminee"
        return reservation
