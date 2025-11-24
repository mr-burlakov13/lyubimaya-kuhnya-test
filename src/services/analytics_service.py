"""
Analytics service with caching.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.cache import InMemoryCache
from src.core.exceptions import ForbiddenException
from src.models.deal import DealStage
from src.repositories.deal_repository import DealRepository
from src.schemas.analytics import (
    DealsByStatus,
    DealsSummary,
    OrganizationAnalytics,
    PerformanceMetrics,
    SalesFunnel,
    SalesFunnelStage,
)


class AnalyticsService:
    """Service for analytics with caching."""

    def __init__(self, session: AsyncSession, cache: InMemoryCache):
        self.session = session
        self.cache = cache
        self.repo = DealRepository(session)

    def _get_cache_key(self, org_id: int, metric: str) -> str:
        """Generate cache key."""
        return f"analytics:{org_id}:{metric}"

    async def get_deals_summary(
        self,
        org_ctx: OrganizationContext,
    ) -> DealsSummary:
        """
        Get deals summary with caching.

        Args:
            org_ctx: Organization context

        Returns:
            Deals summary

        Raises:
            ForbiddenException: If user doesn't have permission
        """
        # Only managers and above can view analytics
        if not org_ctx.can_manage_resources():
            raise ForbiddenException("Only managers and above can view analytics")

        # Try cache first
        cache_key = self._get_cache_key(org_ctx.organization_id, "summary")
        cached = self.cache.get(cache_key)
        if cached:
            return DealsSummary(**cached)

        # Get from database
        data = await self.repo.get_deals_summary(org_ctx.organization_id)

        # Cache for 5 minutes
        self.cache.set(cache_key, data, ttl_seconds=300)

        return DealsSummary(**data)

    async def get_sales_funnel(
        self,
        org_ctx: OrganizationContext,
    ) -> SalesFunnel:
        """
        Get sales funnel statistics.

        Args:
            org_ctx: Organization context

        Returns:
            Sales funnel data
        """
        if not org_ctx.can_manage_resources():
            raise ForbiddenException("Only managers and above can view analytics")

        # Try cache
        cache_key = self._get_cache_key(org_ctx.organization_id, "funnel")
        cached = self.cache.get(cache_key)
        if cached:
            return SalesFunnel(**cached)

        # Get from database
        stages_data = await self.repo.get_sales_funnel(org_ctx.organization_id)

        # Build funnel
        stages = [
            SalesFunnelStage(
                stage=stage["stage"],
                count=stage["count"],
                total_amount=stage["total_amount"],
                average_amount=stage["average_amount"],
            )
            for stage in stages_data
        ]

        total_deals = sum(s.count for s in stages)
        total_amount = sum(s.total_amount for s in stages)

        # Calculate conversion rate (qualification to won)
        summary = await self.repo.get_deals_summary(org_ctx.organization_id)
        qualification_count = next(
            (s.count for s in stages if s.stage == DealStage.QUALIFICATION), 0
        )
        won_count = summary.get("won_deals", 0)
        conversion_rate = (
            (won_count / qualification_count * 100) if qualification_count > 0 else 0.0
        )

        funnel = SalesFunnel(
            stages=stages,
            total_deals=total_deals,
            total_amount=total_amount,
            conversion_rate=conversion_rate,
        )

        # Cache for 5 minutes
        self.cache.set(cache_key, funnel.model_dump(), ttl_seconds=300)

        return funnel

    async def get_deals_by_status(
        self,
        org_ctx: OrganizationContext,
    ) -> list[DealsByStatus]:
        """
        Get deals grouped by status.

        Args:
            org_ctx: Organization context

        Returns:
            List of deals by status
        """
        if not org_ctx.can_manage_resources():
            raise ForbiddenException("Only managers and above can view analytics")

        # Try cache
        cache_key = self._get_cache_key(org_ctx.organization_id, "by_status")
        cached = self.cache.get(cache_key)
        if cached:
            return [DealsByStatus(**item) for item in cached]

        # Get from database
        data = await self.repo.get_deals_by_status(org_ctx.organization_id)

        result = [
            DealsByStatus(
                status=item["status"],
                count=item["count"],
                total_amount=item["total_amount"],
            )
            for item in data
        ]

        # Cache for 5 minutes
        self.cache.set(cache_key, [r.model_dump() for r in result], ttl_seconds=300)

        return result

    async def get_user_performance(
        self,
        org_ctx: OrganizationContext,
    ) -> list[PerformanceMetrics]:
        """
        Get user performance metrics.

        Args:
            org_ctx: Organization context

        Returns:
            List of user performance metrics
        """
        # Only owner/admin can view user performance
        if not org_ctx.is_owner_or_admin():
            raise ForbiddenException("Only owner/admin can view user performance")

        # Try cache
        cache_key = self._get_cache_key(org_ctx.organization_id, "performance")
        cached = self.cache.get(cache_key)
        if cached:
            return [PerformanceMetrics(**item) for item in cached]

        # Get from database
        data = await self.repo.get_user_performance(org_ctx.organization_id)

        result = [PerformanceMetrics(**item) for item in data]

        # Cache for 10 minutes
        self.cache.set(cache_key, [r.model_dump() for r in result], ttl_seconds=600)

        return result

    async def get_organization_analytics(
        self,
        org_ctx: OrganizationContext,
    ) -> OrganizationAnalytics:
        """
        Get complete organization analytics.

        Args:
            org_ctx: Organization context

        Returns:
            Complete analytics
        """
        if not org_ctx.can_manage_resources():
            raise ForbiddenException("Only managers and above can view analytics")

        summary = await self.get_deals_summary(org_ctx)
        funnel = await self.get_sales_funnel(org_ctx)
        by_status = await self.get_deals_by_status(org_ctx)

        return OrganizationAnalytics(
            summary=summary,
            funnel=funnel,
            by_status=by_status,
        )

    def invalidate_cache(self, organization_id: int) -> None:
        """
        Invalidate analytics cache for organization.

        Args:
            organization_id: Organization ID
        """
        metrics = ["summary", "funnel", "by_status", "performance"]
        for metric in metrics:
            cache_key = self._get_cache_key(organization_id, metric)
            self.cache.delete(cache_key)

