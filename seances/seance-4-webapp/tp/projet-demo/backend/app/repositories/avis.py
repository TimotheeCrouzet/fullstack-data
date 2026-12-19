from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Avis, Reservation
from app.core.exceptions import ConflictError


class AvisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_reservation(self, reservation_id: int) -> Reservation | None:
        return self.db.get(Reservation, reservation_id)

    def get_for_reservation(self, reservation_id: int) -> Avis | None:
        return self.db.scalar(
            select(Avis).where(Avis.reservation_id == reservation_id)
        )

    def add(self, avis: Avis) -> Avis:
        try:
            with self.db.begin_nested():
                self.db.add(avis)
                self.db.flush()
        except IntegrityError as exc:
            raise ConflictError("Cette réservation possède déjà un avis") from exc
        self.db.refresh(avis)
        return avis
