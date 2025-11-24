"""
Activity repository.
"""
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.activity import Activity, ActivityType
from src.repositories.base import BaseRepository


class ActivityRepository(BaseRepository[Activity]):
    """Repository for Activity model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Activity, session)

    async def get_by_deal(
        self,
        deal_id: int,
        skip: int = 0,
        limit: int = 100,
        activity_type: ActivityType | None = None,
    ) -> list[Activity]:
        """
        Get activities by deal.

        Args:
            deal_id: Deal ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            activity_type: Filter by activity type

        Returns:
            List of activities
        """
        query = select(Activity).where(Activity.deal_id == deal_id)

        if activity_type is not None:
            query = query.where(Activity.type == activity_type)

        query = (
            query.options(selectinload(Activity.author))
            .offset(skip)
            .limit(limit)
            .order_by(Activity.created_at.desc())
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_by_deal(
        self,
        deal_id: int,
        activity_type: ActivityType | None = None,
    ) -> int:
        """
        Count activities for deal.

        Args:
            deal_id: Deal ID
            activity_type: Filter by activity type

        Returns:
            Number of activities
        """
        query = select(func.count()).select_from(Activity).where(
            Activity.deal_id == deal_id
        )

        if activity_type is not None:
            query = query.where(Activity.type == activity_type)

        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_by_organization(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 100,
        activity_type: ActivityType | None = None,
    ) -> list[Activity]:
        """
        Get activities for organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            activity_type: Filter by activity type

        Returns:
            List of activities
        """
        from src.models.deal import Deal

        query = (
            select(Activity)
            .join(Deal, Activity.deal_id == Deal.id)
            .where(Deal.organization_id == organization_id)
        )

        if activity_type is not None:
            query = query.where(Activity.type == activity_type)

        query = (
            query.options(selectinload(Activity.author), selectinload(Activity.deal))
            .offset(skip)
            .limit(limit)
            .order_by(Activity.created_at.desc())
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def log_activity(
        self,
        deal_id: int,
        author_id: int,
        activity_type: ActivityType,
        payload: dict,
    ) -> Activity:
        """
        Create activity log entry.

        Args:
            deal_id: Deal ID
            author_id: User ID who performed the action
            activity_type: Type of activity
            payload: Activity data

        Returns:
            Created activity
        """
        activity = Activity(
            deal_id=deal_id,
            author_id=author_id,
            type=activity_type,
            payload=payload,
        )

        self.session.add(activity)
        await self.session.flush()
        await self.session.refresh(activity)

        return activity
