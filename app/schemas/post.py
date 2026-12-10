from datetime import datetime

from pydantic import BaseModel, Field, ConfigDict


class PostBase(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    content: str = Field(min_length=1, max_length=10000)


class PostCreate(PostBase):
    tags: list[str] = Field(
        default_factory=list, max_length=10
    )


class PostUpdate(BaseModel):
    title: str | None = Field(
        default=None, min_length=3, max_length=200
    )
    content: str | None = Field(
        default=None, min_length=1, max_length=10000
    )
    tags: list[str] | None = Field(
        default=None, max_length=10
    )


class PostResponse(PostBase):
    id: int
    author_id: int
    image_url: str | None = None
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)