from datetime import datetime

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=72)


class UserUpdate(BaseModel):
    username: str | None = Field(
        default=None, min_length=3, max_length=50
    )
    email: EmailStr | None = None


class UserResponse(UserBase):
    id: int
    profile_picture: str | None = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)