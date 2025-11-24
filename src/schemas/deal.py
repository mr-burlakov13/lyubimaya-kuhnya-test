"""
Deal schemas.
"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from src.models.deal import DealStage, DealStatus


class DealBase(BaseModel):
    """Base deal schema."""

    title: str = Field(..., min_length=1, max_length=255)
    amount: Decimal = Field(..., ge=0, description="Deal amount (non-negative)")
    currency: str = Field(default="USD", max_length=3)
    status: DealStatus = Field(default=DealStatus.NEW)
    stage: DealStage = Field(default=DealStage.QUALIFICATION)


class DealCreate(DealBase):
    """Create deal request."""

    contact_id: int


class DealUpdate(BaseModel):
    """Update deal request."""

    title: str | None = Field(None, min_length=1, max_length=255)
    amount: Decimal | None = Field(None, ge=0)
    currency: str | None = Field(None, max_length=3)
    status: DealStatus | None = None
    stage: DealStage | None = None
    owner_id: int | None = None
    contact_id: int | None = None


class DealResponse(DealBase):
    """Deal response."""

    id: int
    organization_id: int
    contact_id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DealListResponse(BaseModel):
    """Paginated deal list response."""

    items: list[DealResponse]
    total: int
    page: int
    page_size: int


class DealWithContactResponse(DealResponse):
    """Deal response with contact info."""

    contact_name: str
    contact_email: str | None

    model_config = ConfigDict(from_attributes=True)

