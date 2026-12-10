from datetime import datetime

from pydantic import BaseModel, ConfigDict


class FollowResponse(BaseModel):
    follower_id: int
    following_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)