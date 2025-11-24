"""
Contact schemas.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ContactBase(BaseModel):
    """Base contact schema."""

    name: str = Field(..., min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=50)


class ContactCreate(ContactBase):
    """Create contact request."""

    pass


class ContactUpdate(BaseModel):
    """Update contact request."""

    name: str | None = Field(None, min_length=1, max_length=255)
    email: EmailStr | None = None
    phone: str | None = Field(None, max_length=50)
    owner_id: int | None = None


class ContactResponse(ContactBase):
    """Contact response."""

    id: int
    organization_id: int
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ContactListResponse(BaseModel):
    """Paginated contact list response."""

    items: list[ContactResponse]
    total: int
    page: int
    page_size: int

