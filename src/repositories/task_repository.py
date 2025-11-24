"""
Task repository.
"""
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.task import Task
from src.repositories.base import BaseRepository


class TaskRepository(BaseRepository[Task]):
    """Repository for Task model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Task, session)

    async def get_by_deal(
        self,
        deal_id: int,
        skip: int = 0,
        limit: int = 100,
        is_done: bool | None = None,
    ) -> list[Task]:
        """
        Get tasks by deal.

        Args:
            deal_id: Deal ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            is_done: Filter by completion status

        Returns:
            List of tasks
        """
        query = select(Task).where(Task.deal_id == deal_id)

        if is_done is not None:
            query = query.where(Task.is_done == is_done)

        query = query.offset(skip).limit(limit).order_by(Task.created_at.asc())

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_by_deal(
        self,
        deal_id: int,
        is_done: bool | None = None,
    ) -> int:
        """
        Count tasks for deal.

        Args:
            deal_id: Deal ID
            is_done: Filter by completion status

        Returns:
            Number of tasks
        """
        query = select(func.count()).select_from(Task).where(Task.deal_id == deal_id)

        if is_done is not None:
            query = query.where(Task.is_done == is_done)

        result = await self.session.execute(query)
        return result.scalar() or 0

    async def get_overdue_tasks(
        self,
        organization_id: int,
        today: date | None = None,
    ) -> list[Task]:
        """
        Get overdue tasks for organization.

        Args:
            organization_id: Organization ID
            today: Today's date (defaults to current date)

        Returns:
            List of overdue tasks
        """
        if today is None:
            today = date.today()

        # Join with Deal to filter by organization
        from src.models.deal import Deal

        query = (
            select(Task)
            .join(Deal, Task.deal_id == Deal.id)
            .where(
                Deal.organization_id == organization_id,
                Task.is_done == False,  # noqa: E712
                Task.due_date < today,
            )
            .order_by(Task.due_date.asc())
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_upcoming_tasks(
        self,
        organization_id: int,
        days_ahead: int = 7,
    ) -> list[Task]:
        """
        Get upcoming tasks for organization.

        Args:
            organization_id: Organization ID
            days_ahead: Number of days to look ahead

        Returns:
            List of upcoming tasks
        """
        from datetime import timedelta

        from src.models.deal import Deal

        today = date.today()
        future_date = today + timedelta(days=days_ahead)

        query = (
            select(Task)
            .join(Deal, Task.deal_id == Deal.id)
            .where(
                Deal.organization_id == organization_id,
                Task.is_done == False,  # noqa: E712
                Task.due_date >= today,
                Task.due_date <= future_date,
            )
            .order_by(Task.due_date.asc())
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())
