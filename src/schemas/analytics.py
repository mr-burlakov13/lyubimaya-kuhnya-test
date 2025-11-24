"""
Analytics schemas.
"""
from decimal import Decimal

from pydantic import BaseModel

from src.models.deal import DealStage, DealStatus


class DealsSummary(BaseModel):
    """Deals summary statistics."""

    total_deals: int
    total_amount: Decimal
    won_deals: int
    won_amount: Decimal
    lost_deals: int
    lost_amount: Decimal
    active_deals: int
    active_amount: Decimal
    average_deal_size: Decimal
    win_rate: float  # Percentage


class SalesFunnelStage(BaseModel):
    """Sales funnel stage statistics."""

    stage: DealStage
    count: int
    total_amount: Decimal
    average_amount: Decimal


class SalesFunnel(BaseModel):
    """Sales funnel statistics."""

    stages: list[SalesFunnelStage]
    total_deals: int
    total_amount: Decimal
    conversion_rate: float  # From lead to won


class DealsByStatus(BaseModel):
    """Deals grouped by status."""

    status: DealStatus
    count: int
    total_amount: Decimal


class PerformanceMetrics(BaseModel):
    """User performance metrics."""

    user_id: int
    user_name: str
    total_deals: int
    won_deals: int
    lost_deals: int
    total_amount: Decimal
    won_amount: Decimal
    win_rate: float


class OrganizationAnalytics(BaseModel):
    """Complete organization analytics."""

    summary: DealsSummary
    funnel: SalesFunnel
    by_status: list[DealsByStatus]

