"""
Activity schemas.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.models.activity import ActivityType


class ActivityResponse(BaseModel):
    """Activity response."""

    id: int
    deal_id: int
    author_id: int
    type: ActivityType
    payload: dict
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ActivityListResponse(BaseModel):
    """Paginated activity list response."""

    items: list[ActivityResponse]
    total: int
    page: int
    page_size: int


class ActivityWithAuthorResponse(ActivityResponse):
    """Activity response with author name."""

    author_name: str

    model_config = ConfigDict(from_attributes=True)

