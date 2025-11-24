"""
Analytics API endpoints.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.cache import cache
from src.core.database import get_db
from src.schemas.analytics import (
    DealsByStatus,
    DealsSummary,
    OrganizationAnalytics,
    PerformanceMetrics,
    SalesFunnel,
)
from src.services.analytics_service import AnalyticsService

router = APIRouter()


@router.get(
    "/summary",
    response_model=DealsSummary,
    summary="Get deals summary",
    description="Get summary statistics for deals (managers+ only).",
)
async def get_deals_summary(
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealsSummary:
    """Get deals summary statistics."""
    service = AnalyticsService(db, cache)
    return await service.get_deals_summary(org_ctx)


@router.get(
    "/funnel",
    response_model=SalesFunnel,
    summary="Get sales funnel",
    description="Get sales funnel statistics by stage (managers+ only).",
)
async def get_sales_funnel(
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> SalesFunnel:
    """Get sales funnel statistics."""
    service = AnalyticsService(db, cache)
    return await service.get_sales_funnel(org_ctx)


@router.get(
    "/by-status",
    response_model=list[DealsByStatus],
    summary="Get deals by status",
    description="Get deals grouped by status (managers+ only).",
)
async def get_deals_by_status(
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> list[DealsByStatus]:
    """Get deals grouped by status."""
    service = AnalyticsService(db, cache)
    return await service.get_deals_by_status(org_ctx)


@router.get(
    "/performance",
    response_model=list[PerformanceMetrics],
    summary="Get user performance",
    description="Get performance metrics by user (owner/admin only).",
)
async def get_user_performance(
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> list[PerformanceMetrics]:
    """Get user performance metrics."""
    service = AnalyticsService(db, cache)
    return await service.get_user_performance(org_ctx)


@router.get(
    "/",
    response_model=OrganizationAnalytics,
    summary="Get organization analytics",
    description="Get complete analytics dashboard (managers+ only).",
)
async def get_organization_analytics(
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> OrganizationAnalytics:
    """Get complete organization analytics."""
    service = AnalyticsService(db, cache)
    return await service.get_organization_analytics(org_ctx)

