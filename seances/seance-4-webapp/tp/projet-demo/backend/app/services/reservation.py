from app.core.exceptions import ConflictError, NotFoundError
from app.models import Reservation
from app.repositories.reservation import ReservationRepository
from app.schemas.reservation import ReservationCreate, ReservationUpdate


class ReservationService:
    def __init__(self, repository: ReservationRepository) -> None:
        self.repository = repository

    def create(self, payload: ReservationCreate) -> Reservation:
        item = self.repository.get_item(payload.item_id)
        if item is None:
            raise NotFoundError(f"Item {payload.item_id} introuvable")
        if not item.disponible:
            raise ConflictError("Cet item n'est pas disponible")
        if not self.repository.user_exists(payload.borrower_id):
            raise NotFoundError(f"Utilisateur {payload.borrower_id} introuvable")
        if self.repository.has_overlap(payload.item_id, payload.date_debut, payload.date_fin):
            raise ConflictError("Le créneau demandé chevauche une réservation active")
        return self.repository.add(Reservation(**payload.model_dump()))

    def list(self, **filters) -> list[Reservation]:
        return self.repository.list(**filters)

    def get(self, reservation_id: int) -> Reservation:
        reservation = self.repository.get(reservation_id)
        if reservation is None:
            raise NotFoundError(f"Reservation {reservation_id} introuvable")
        return reservation

    def update(self, reservation_id: int, payload: ReservationUpdate) -> Reservation:
        reservation = self.get(reservation_id)
        if reservation.statut != "active":
            raise ConflictError("Seule une réservation active peut être annulée")
        reservation.statut = payload.statut
        return reservation
