"""
Common Pydantic schemas.
"""
from pydantic import BaseModel, ConfigDict


class PaginatedResponse(BaseModel):
    """Base paginated response."""

    items: list
    total: int
    page: int
    page_size: int

    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    """Error response."""

    error: str
    message: str
    details: dict | None = None

