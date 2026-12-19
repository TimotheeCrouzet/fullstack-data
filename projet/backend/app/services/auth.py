from datetime import datetime, timedelta, timezone

from app.core.exceptions import EmailAlreadyUsedError
from app.core.config import settings
from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models import RefreshToken, User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository


class AuthService:
    def __init__(self, users: UserRepository, refresh_tokens: RefreshTokenRepository) -> None:
        self.users = users
        self.refresh_tokens = refresh_tokens

    def register(self, *, email: str, password: str, display_name: str) -> User:
        if self.users.get_by_email(email) is not None:
            raise EmailAlreadyUsedError("Un compte existe déjà avec cet email")
        return self.users.add(
            User(
                email=email,
                display_name=display_name,
                password_hash=hash_password(password),
            )
        )

    def authenticate(self, *, email: str, password: str) -> User | None:
        user = self.users.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            return None
        return user

    def issue_tokens(self, user_id: int) -> dict[str, str | int]:
        refresh_token = create_refresh_token()
        self.refresh_tokens.add(
            RefreshToken(
                token_hash=hash_refresh_token(refresh_token),
                user_id=user_id,
                expires_at=datetime.now(timezone.utc)
                + timedelta(days=settings.refresh_token_expire_days),
            )
        )
        return {
            "access_token": create_access_token(user_id),
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": settings.jwt_expire_minutes * 60,
            "refresh_expires_in": settings.refresh_token_expire_days * 86400,
        }

    def refresh(self, token: str) -> dict[str, str | int] | None:
        stored = self.refresh_tokens.consume(hash_refresh_token(token))
        if stored is None or stored.expires_at <= datetime.now(timezone.utc):
            return None
        return self.issue_tokens(stored.user_id)

    def revoke_refresh_token(self, token: str) -> None:
        self.refresh_tokens.consume(hash_refresh_token(token))
