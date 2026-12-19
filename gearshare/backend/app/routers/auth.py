from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from app.api.deps import CurrentUser, DbSession
from app.models import User
from app.repositories.refresh_token import RefreshTokenRepository
from app.repositories.user import UserRepository
from app.schemas.user import RefreshTokenCreate, TokenRead, UserCreate, UserRead
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(payload: UserCreate, db: DbSession) -> User:
    return AuthService(UserRepository(db), RefreshTokenRepository(db)).register(
        email=payload.email,
        password=payload.password,
        display_name=payload.display_name,
    )


@router.post("/login", response_model=TokenRead)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession
) -> TokenRead:
    service = AuthService(UserRepository(db), RefreshTokenRepository(db))
    user = service.authenticate(
        email=form.username,
        password=form.password,
    )
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenRead(**service.issue_tokens(user.id))


@router.post("/refresh", response_model=TokenRead)
def refresh(payload: RefreshTokenCreate, db: DbSession) -> TokenRead:
    tokens = AuthService(UserRepository(db), RefreshTokenRepository(db)).refresh(
        payload.refresh_token
    )
    if tokens is None:
        raise HTTPException(status_code=401, detail="Jeton de renouvellement invalide")
    return TokenRead(**tokens)


@router.post("/logout", status_code=204)
def logout(payload: RefreshTokenCreate, db: DbSession) -> None:
    AuthService(UserRepository(db), RefreshTokenRepository(db)).revoke_refresh_token(
        payload.refresh_token
    )


@router.get("/me", response_model=UserRead)
def me(current_user: CurrentUser) -> User:
    return current_user
