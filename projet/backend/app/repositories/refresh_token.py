from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import RefreshToken


class RefreshTokenRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, token: RefreshToken) -> None:
        self.db.add(token)
        self.db.flush()

    def consume(self, token_hash: str) -> RefreshToken | None:
        token = self.db.scalar(
            select(RefreshToken)
            .where(RefreshToken.token_hash == token_hash)
            .with_for_update()
        )
        if token is not None:
            self.db.delete(token)
            self.db.flush()
        return token
