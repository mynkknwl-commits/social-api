from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.user import UserCreate, UserResponse
from app.schemas.auth import (
    LoginRequest,
    TokenResponse,
    RefreshTokenRequest,
    LogoutRequest
)
from app.schemas.common import MessageResponse

from app.services.auth import (
    register_user,
    login_user,
    refresh_tokens,
    logout_user
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(
    data: UserCreate,
    db: Session = Depends(get_db)
):
    return register_user(db, data)


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    return login_user(db, data)


@router.post("/refresh", response_model=TokenResponse)
def refresh(
    data: RefreshTokenRequest,
    db: Session = Depends(get_db)
):
    return refresh_tokens(db, data.refresh_token)


@router.post("/logout", response_model=MessageResponse)
def logout(
    data: LogoutRequest,
    db: Session = Depends(get_db)
):
    logout_user(db, data.refresh_token)

    return MessageResponse(
        message="Logged out successfully"
    )