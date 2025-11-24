"""
Deal repository.
"""
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.deal import Deal, DealStage, DealStatus
from src.models.user import User
from src.repositories.base import BaseRepository


class DealRepository(BaseRepository[Deal]):
    """Repository for Deal model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Deal, session)

    async def get_by_organization(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 100,
        status: DealStatus | None = None,
        stage: DealStage | None = None,
        owner_id: int | None = None,
    ) -> list[Deal]:
        """
        Get deals by organization with filters.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by status
            stage: Filter by stage
            owner_id: Filter by owner

        Returns:
            List of deals
        """
        query = select(Deal).where(Deal.organization_id == organization_id)

        if status is not None:
            query = query.where(Deal.status == status)
        if stage is not None:
            query = query.where(Deal.stage == stage)
        if owner_id is not None:
            query = query.where(Deal.owner_id == owner_id)

        query = (
            query.options(selectinload(Deal.contact), selectinload(Deal.owner))
            .offset(skip)
            .limit(limit)
            .order_by(Deal.created_at.desc())
        )

        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def count_by_organization(
        self,
        organization_id: int,
        status: DealStatus | None = None,
        stage: DealStage | None = None,
        owner_id: int | None = None,
    ) -> int:
        """
        Count deals in organization with filters.

        Args:
            organization_id: Organization ID
            status: Filter by status
            stage: Filter by stage
            owner_id: Filter by owner

        Returns:
            Number of deals
        """
        query = select(func.count()).select_from(Deal).where(
            Deal.organization_id == organization_id
        )

        if status is not None:
            query = query.where(Deal.status == status)
        if stage is not None:
            query = query.where(Deal.stage == stage)
        if owner_id is not None:
            query = query.where(Deal.owner_id == owner_id)

        result = await self.session.execute(query)
        return result.scalar() or 0

    async def list_by_organization(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 20,
        status: list[DealStatus] | None = None,
        stage: DealStage | None = None,
        owner_id: int | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
        order_by: str = "created_at",
        order_desc: bool = True,
    ) -> tuple[list[Deal], int]:
        """
        List deals in organization with filters and sorting.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by status(es)
            stage: Filter by stage
            owner_id: Filter by owner ID
            min_amount: Minimum amount
            max_amount: Maximum amount
            order_by: Field to order by
            order_desc: Order descending if True

        Returns:
            Tuple of (deals list, total count)
        """
        query = select(Deal).where(Deal.organization_id == organization_id)

        # Apply filters
        if status:
            query = query.where(Deal.status.in_(status))

        if stage:
            query = query.where(Deal.stage == stage)

        if owner_id is not None:
            query = query.where(Deal.owner_id == owner_id)

        if min_amount is not None:
            query = query.where(Deal.amount >= min_amount)

        if max_amount is not None:
            query = query.where(Deal.amount <= max_amount)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.session.execute(count_query)
        total = total_result.scalar_one()

        # Apply sorting
        order_column = getattr(Deal, order_by, Deal.created_at)
        if order_desc:
            query = query.order_by(order_column.desc())
        else:
            query = query.order_by(order_column.asc())

        # Get paginated results with relationships
        query = (
            query.options(
                selectinload(Deal.contact),
                selectinload(Deal.owner),
            )
            .offset(skip)
            .limit(limit)
        )
        result = await self.session.execute(query)
        deals = list(result.scalars().all())

        return deals, total

    async def get_by_contact(
        self,
        contact_id: int,
        organization_id: int,
    ) -> list[Deal]:
        """
        Get deals by contact.

        Args:
            contact_id: Contact ID
            organization_id: Organization ID

        Returns:
            List of deals
        """
        stmt = (
            select(Deal)
            .where(
                Deal.contact_id == contact_id,
                Deal.organization_id == organization_id,
            )
            .order_by(Deal.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_by_owner(
        self,
        organization_id: int,
        owner_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Deal]:
        """
        Get deals by owner.

        Args:
            organization_id: Organization ID
            owner_id: Owner user ID
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of deals
        """
        stmt = (
            select(Deal)
            .where(
                Deal.organization_id == organization_id,
                Deal.owner_id == owner_id,
            )
            .options(selectinload(Deal.contact))
            .offset(skip)
            .limit(limit)
            .order_by(Deal.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get_with_relations(self, deal_id: int) -> Deal | None:
        """
        Get deal with all relationships loaded.

        Args:
            deal_id: Deal ID

        Returns:
            Deal instance with relationships or None
        """
        result = await self.session.execute(
            select(Deal)
            .where(Deal.id == deal_id)
            .options(
                selectinload(Deal.contact),
                selectinload(Deal.owner),
                selectinload(Deal.tasks),
                selectinload(Deal.activities),
            )
        )
        return result.scalar_one_or_none()

    async def create_deal(
        self,
        organization_id: int,
        contact_id: int,
        owner_id: int,
        title: str,
        amount: Decimal = Decimal("0.00"),
        currency: str = "USD",
        status: DealStatus = DealStatus.NEW,
        stage: DealStage = DealStage.QUALIFICATION,
    ) -> Deal:
        """
        Create new deal.

        Args:
            organization_id: Organization ID
            contact_id: Contact ID
            owner_id: Owner user ID
            title: Deal title
            amount: Deal amount
            currency: Currency code
            status: Deal status
            stage: Deal stage

        Returns:
            Created deal instance
        """
        return await self.create(
            organization_id=organization_id,
            contact_id=contact_id,
            owner_id=owner_id,
            title=title,
            amount=amount,
            currency=currency,
            status=status,
            stage=stage,
        )

    # Analytics methods

    async def get_deals_summary(
        self,
        organization_id: int,
    ) -> dict:
        """
        Get deals summary statistics.

        Args:
            organization_id: Organization ID

        Returns:
            Dictionary with summary statistics
        """
        # Total deals and amount
        total_query = select(
            func.count(Deal.id).label("total_deals"),
            func.coalesce(func.sum(Deal.amount), 0).label("total_amount"),
        ).where(Deal.organization_id == organization_id)

        total_result = await self.session.execute(total_query)
        total_row = total_result.one()

        # Won deals
        won_query = select(
            func.count(Deal.id).label("won_deals"),
            func.coalesce(func.sum(Deal.amount), 0).label("won_amount"),
        ).where(
            Deal.organization_id == organization_id,
            Deal.status == DealStatus.WON,
        )

        won_result = await self.session.execute(won_query)
        won_row = won_result.one()

        # Lost deals
        lost_query = select(
            func.count(Deal.id).label("lost_deals"),
            func.coalesce(func.sum(Deal.amount), 0).label("lost_amount"),
        ).where(
            Deal.organization_id == organization_id,
            Deal.status == DealStatus.LOST,
        )

        lost_result = await self.session.execute(lost_query)
        lost_row = lost_result.one()

        # Active deals (NEW, IN_PROGRESS)
        active_query = select(
            func.count(Deal.id).label("active_deals"),
            func.coalesce(func.sum(Deal.amount), 0).label("active_amount"),
        ).where(
            Deal.organization_id == organization_id,
            Deal.status.in_([DealStatus.NEW, DealStatus.IN_PROGRESS]),
        )

        active_result = await self.session.execute(active_query)
        active_row = active_result.one()

        # Calculate average and win rate
        total_deals = total_row.total_deals or 0
        total_amount = total_row.total_amount or Decimal("0")
        won_deals = won_row.won_deals or 0
        closed_deals = won_deals + (lost_row.lost_deals or 0)

        average_deal_size = total_amount / total_deals if total_deals > 0 else Decimal("0")
        win_rate = (won_deals / closed_deals * 100) if closed_deals > 0 else 0.0

        return {
            "total_deals": total_deals,
            "total_amount": total_amount,
            "won_deals": won_deals,
            "won_amount": won_row.won_amount or Decimal("0"),
            "lost_deals": lost_row.lost_deals or 0,
            "lost_amount": lost_row.lost_amount or Decimal("0"),
            "active_deals": active_row.active_deals or 0,
            "active_amount": active_row.active_amount or Decimal("0"),
            "average_deal_size": average_deal_size,
            "win_rate": win_rate,
        }

    async def get_sales_funnel(
        self,
        organization_id: int,
    ) -> list[dict]:
        """
        Get sales funnel statistics by stage.

        Args:
            organization_id: Organization ID

        Returns:
            List of stage statistics
        """
        query = (
            select(
                Deal.stage,
                func.count(Deal.id).label("count"),
                func.coalesce(func.sum(Deal.amount), 0).label("total_amount"),
                func.coalesce(func.avg(Deal.amount), 0).label("average_amount"),
            )
            .where(
                Deal.organization_id == organization_id,
                Deal.status.in_([DealStatus.NEW, DealStatus.IN_PROGRESS]),
            )
            .group_by(Deal.stage)
            .order_by(Deal.stage)
        )

        result = await self.session.execute(query)
        rows = result.all()

        return [
            {
                "stage": row.stage,
                "count": row.count,
                "total_amount": row.total_amount,
                "average_amount": row.average_amount,
            }
            for row in rows
        ]

    async def get_deals_by_status(
        self,
        organization_id: int,
    ) -> list[dict]:
        """
        Get deals grouped by status.

        Args:
            organization_id: Organization ID

        Returns:
            List of status statistics
        """
        query = (
            select(
                Deal.status,
                func.count(Deal.id).label("count"),
                func.coalesce(func.sum(Deal.amount), 0).label("total_amount"),
            )
            .where(Deal.organization_id == organization_id)
            .group_by(Deal.status)
            .order_by(Deal.status)
        )

        result = await self.session.execute(query)
        rows = result.all()

        return [
            {
                "status": row.status,
                "count": row.count,
                "total_amount": row.total_amount,
            }
            for row in rows
        ]

    async def get_user_performance(
        self,
        organization_id: int,
    ) -> list[dict]:
        """
        Get performance metrics by user.

        Args:
            organization_id: Organization ID

        Returns:
            List of user performance metrics
        """
        query = (
            select(
                Deal.owner_id,
                User.name.label("user_name"),
                func.count(Deal.id).label("total_deals"),
                func.count(func.nullif(Deal.status != DealStatus.WON, True)).label(
                    "won_deals"
                ),
                func.count(func.nullif(Deal.status != DealStatus.LOST, True)).label(
                    "lost_deals"
                ),
                func.coalesce(func.sum(Deal.amount), 0).label("total_amount"),
                func.coalesce(
                    func.sum(
                        func.case((Deal.status == DealStatus.WON, Deal.amount), else_=0)
                    ),
                    0,
                ).label("won_amount"),
            )
            .join(User, Deal.owner_id == User.id)
            .where(Deal.organization_id == organization_id)
            .group_by(Deal.owner_id, User.name)
            .order_by(func.sum(Deal.amount).desc())
        )

        result = await self.session.execute(query)
        rows = result.all()

        performance = []
        for row in rows:
            won_deals = row.won_deals or 0
            lost_deals = row.lost_deals or 0
            closed_deals = won_deals + lost_deals
            win_rate = (won_deals / closed_deals * 100) if closed_deals > 0 else 0.0

            performance.append(
                {
                    "user_id": row.owner_id,
                    "user_name": row.user_name,
                    "total_deals": row.total_deals,
                    "won_deals": won_deals,
                    "lost_deals": lost_deals,
                    "total_amount": row.total_amount,
                    "won_amount": row.won_amount,
                    "win_rate": win_rate,
                }
            )

        return performance
