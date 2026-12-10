from datetime import datetime

from pydantic import BaseModel, ConfigDict


class LikeResponse(BaseModel):
    user_id: int
    post_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CommentLikeResponse(BaseModel):
    user_id: int
    comment_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)