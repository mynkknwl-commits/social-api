from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy import select, or_, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.refresh_token import RefreshToken

from app.schemas.user import UserCreate
from app.api.auth import LoginRequest, TokenResponse

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_refresh_token,
    get_refresh_token_expiry
)


# Used to reduce timing differences during failed login
DUMMY_HASH = hash_password("dummy-password")



def register_user(db: Session, data: UserCreate) -> User:

    existing_user = db.scalar(
        select(User).where(
            or_(
                User.email == data.email,
                User.username == data.username
            )
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already exists"
        )

    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password)
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already exists"
        )

    db.refresh(user)

    return user




def issue_token_pair(
    db: Session,
    user: User,
    family_id=None
) -> TokenResponse:

    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token()

    token_record = RefreshToken(
        user_id=user.id,
        token_hash=hash_refresh_token(refresh_token),
        family_id=family_id or uuid4(),
        expires_at=get_refresh_token_expiry()
    )

    db.add(token_record)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token
    )




def login_user(
    db: Session,
    data: LoginRequest
) -> TokenResponse:

    user = db.scalar(
        select(User).where(User.email == data.email)
    )

    stored_hash = (
        user.hashed_password if user else DUMMY_HASH
    )

    valid_password = verify_password(
        data.password,
        stored_hash
    )

    if not user or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    tokens = issue_token_pair(db, user)

    db.commit()

    return tokens




def revoke_token_family(db: Session, family_id):

    db.execute(
        update(RefreshToken)
        .where(
            RefreshToken.family_id == family_id,
            RefreshToken.revoked_at.is_(None)
        )
        .values(
            revoked_at=datetime.now(timezone.utc)
        )
    )




def refresh_tokens(
    db: Session,
    refresh_token: str
) -> TokenResponse:

    token_hash = hash_refresh_token(refresh_token)

    # Identify the token owner
    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        )
    )

    if token_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Serialize refresh operations for this user
    user = db.scalar(
        select(User)
        .where(User.id == token_record.user_id)
        .with_for_update()
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    # Reload token state after acquiring the lock
    token_record = db.scalar(
        select(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .execution_options(populate_existing=True)
        .with_for_update()
    )

    if token_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

    now = datetime.now(timezone.utc)

    # Detect refresh token reuse
    if token_record.revoked_at is not None:

        revoke_token_family(
            db,
            token_record.family_id
        )

        db.commit()

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token reuse detected"
        )

    if token_record.expires_at <= now:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Revoke the old refresh token
    token_record.revoked_at = now

    # Issue new tokens within the same family
    tokens = issue_token_pair(
        db,
        user,
        family_id=token_record.family_id
    )

    db.commit()

    return tokens




def logout_user(
    db: Session,
    refresh_token: str
) -> None:

    token_hash = hash_refresh_token(refresh_token)

    token_record = db.scalar(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash
        )
    )

    if token_record is None:
        return

    user = db.scalar(
        select(User)
        .where(User.id == token_record.user_id)
        .with_for_update()
    )

    if user is None:
        return

    revoke_token_family(
        db,
        token_record.family_id
    )

    db.commit()