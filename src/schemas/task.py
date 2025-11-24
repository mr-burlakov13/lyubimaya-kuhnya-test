"""
Task schemas.
"""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class TaskBase(BaseModel):
    """Base task schema."""

    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    due_date: date | None = None
    is_done: bool = False


class TaskCreate(TaskBase):
    """Create task request."""

    pass


class TaskUpdate(BaseModel):
    """Update task request."""

    title: str | None = Field(None, min_length=1, max_length=255)
    description: str | None = Field(None, max_length=1000)
    due_date: date | None = None
    is_done: bool | None = None


class TaskResponse(TaskBase):
    """Task response."""

    id: int
    deal_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    """Paginated task list response."""

    items: list[TaskResponse]
    total: int
    page: int
    page_size: int

