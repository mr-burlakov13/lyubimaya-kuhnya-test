"""
Activity service with business logic and logging.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.exceptions import ForbiddenException, NotFoundException
from src.models.activity import Activity, ActivityType
from src.repositories.activity_repository import ActivityRepository
from src.repositories.deal_repository import DealRepository


class ActivityService:
    """Service for activity logging and retrieval."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ActivityRepository(session)
        self.deal_repo = DealRepository(session)

    async def log_activity(
        self,
        deal_id: int,
        author_id: int,
        activity_type: ActivityType,
        payload: dict,
    ) -> Activity:
        """
        Log activity for deal.

        Args:
            deal_id: Deal ID
            author_id: User ID who performed action
            activity_type: Type of activity
            payload: Activity data

        Returns:
            Created activity
        """
        return await self.repo.log_activity(
            deal_id=deal_id,
            author_id=author_id,
            activity_type=activity_type,
            payload=payload,
        )

    async def get_deal_activities(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        skip: int = 0,
        limit: int = 100,
        activity_type: ActivityType | None = None,
    ) -> tuple[list[Activity], int]:
        """
        Get activities for deal.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            activity_type: Filter by activity type

        Returns:
            Tuple of (activities list, total count)

        Raises:
            NotFoundException: If deal not found
            ForbiddenException: If user doesn't have access
        """
        # Validate deal access
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal:
            raise NotFoundException(f"Deal {deal_id} not found")

        if deal.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Deal belongs to different organization")

        # Members can only see activities for their own deals
        if not org_ctx.can_manage_resources() and deal.owner_id != org_ctx.user_id:
            raise ForbiddenException("You can only view activities for your own deals")

        # Get activities
        activities = await self.repo.get_by_deal(deal_id, skip, limit, activity_type)
        total = await self.repo.count_by_deal(deal_id, activity_type)

        return activities, total

    async def get_organization_activities(
        self,
        org_ctx: OrganizationContext,
        skip: int = 0,
        limit: int = 100,
        activity_type: ActivityType | None = None,
    ) -> list[Activity]:
        """
        Get recent activities for organization.

        Args:
            org_ctx: Organization context
            skip: Number of records to skip
            limit: Maximum number of records to return
            activity_type: Filter by activity type

        Returns:
            List of recent activities

        Raises:
            ForbiddenException: If user doesn't have permission
        """
        # Only managers and above can view organization-wide activities
        if not org_ctx.can_manage_resources():
            raise ForbiddenException(
                "Only managers and above can view organization activities"
            )

        return await self.repo.get_by_organization(
            org_ctx.organization_id, skip, limit, activity_type
        )

