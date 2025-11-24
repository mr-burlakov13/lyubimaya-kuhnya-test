"""
Deal service with business logic.
"""
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.exceptions import (
    BusinessRuleException,
    ForbiddenException,
    NotFoundException,
)
from src.models.activity import ActivityType
from src.models.deal import Deal, DealStage, DealStatus
from src.repositories.contact_repository import ContactRepository
from src.repositories.deal_repository import DealRepository


class DealService:
    """Service for deal business logic."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = DealRepository(session)
        self.contact_repo = ContactRepository(session)

    async def create_deal(
        self,
        org_ctx: OrganizationContext,
        contact_id: int,
        title: str,
        amount: Decimal,
        currency: str = "USD",
        status: DealStatus = DealStatus.NEW,
        stage: DealStage = DealStage.QUALIFICATION,
    ) -> Deal:
        """
        Create new deal.

        Args:
            org_ctx: Organization context
            contact_id: Contact ID
            title: Deal title
            amount: Deal amount
            currency: Currency code
            status: Deal status
            stage: Deal stage

        Returns:
            Created deal

        Raises:
            NotFoundException: If contact not found
            BusinessRuleException: If contact belongs to different organization
        """
        # Validate contact exists and belongs to organization
        contact = await self.contact_repo.get_by_id(contact_id)
        if not contact:
            raise NotFoundException(f"Contact {contact_id} not found")

        if contact.organization_id != org_ctx.organization_id:
            raise BusinessRuleException(
                "Contact belongs to different organization"
            )

        # Validate amount
        if amount < 0:
            raise BusinessRuleException("Deal amount must be non-negative")

        # Create deal
        deal = Deal(
            organization_id=org_ctx.organization_id,
            contact_id=contact_id,
            owner_id=org_ctx.user_id,
            title=title,
            amount=amount,
            currency=currency,
            status=status,
            stage=stage,
        )

        self.session.add(deal)
        await self.session.flush()
        await self.session.refresh(deal)

        # Log activity
        await self._log_activity(
            deal_id=deal.id,
            author_id=org_ctx.user_id,
            activity_type=ActivityType.COMMENT,  # Using COMMENT as general activity type
            payload={
                "action": "deal_created",
                "title": title,
                "amount": float(amount),
                "currency": currency,
                "contact_id": contact_id,
            },
        )

        return deal

    async def get_deal(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
    ) -> Deal:
        """
        Get deal by ID.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID

        Returns:
            Deal

        Raises:
            NotFoundException: If deal not found
            ForbiddenException: If deal belongs to different organization
        """
        deal = await self.repo.get_by_id(deal_id)

        if not deal:
            raise NotFoundException(f"Deal {deal_id} not found")

        if deal.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Deal belongs to different organization")

        return deal

    async def list_deals(
        self,
        org_ctx: OrganizationContext,
        skip: int = 0,
        limit: int = 100,
        status: DealStatus | None = None,
        stage: DealStage | None = None,
        owner_id: int | None = None,
    ) -> tuple[list[Deal], int]:
        """
        List deals in organization.

        Args:
            org_ctx: Organization context
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by status
            stage: Filter by stage
            owner_id: Filter by owner (optional)

        Returns:
            Tuple of (deals list, total count)
        """
        # Members can only see own deals
        if not org_ctx.can_manage_resources() and not owner_id:
            owner_id = org_ctx.user_id
        elif not org_ctx.can_manage_resources() and owner_id != org_ctx.user_id:
            raise ForbiddenException("You can only view your own deals")

        # Get deals
        deals = await self.repo.get_by_organization(
            org_ctx.organization_id,
            skip=skip,
            limit=limit,
            status=status,
            stage=stage,
            owner_id=owner_id,
        )

        # Get total count
        total = await self.repo.count_by_organization(
            org_ctx.organization_id,
            status=status,
            stage=stage,
            owner_id=owner_id,
        )

        return deals, total

    async def update_deal(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        title: str | None = None,
        amount: Decimal | None = None,
        currency: str | None = None,
        status: DealStatus | None = None,
        stage: DealStage | None = None,
        owner_id: int | None = None,
        contact_id: int | None = None,
    ) -> Deal:
        """
        Update deal.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            title: New title
            amount: New amount
            currency: New currency
            status: New status
            stage: New stage
            owner_id: New owner ID
            contact_id: New contact ID

        Returns:
            Updated deal

        Raises:
            NotFoundException: If deal or contact not found
            ForbiddenException: If user can't modify deal
            BusinessRuleException: If validation fails
        """
        # Get deal
        deal = await self.get_deal(org_ctx, deal_id)

        # Check permissions
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only modify your own deals")

        # Validate amount if provided
        if amount is not None and amount < 0:
            raise BusinessRuleException("Deal amount must be non-negative")

        # Validate contact if changing
        if contact_id is not None and contact_id != deal.contact_id:
            contact = await self.contact_repo.get_by_id(contact_id)
            if not contact:
                raise NotFoundException(f"Contact {contact_id} not found")
            if contact.organization_id != org_ctx.organization_id:
                raise BusinessRuleException(
                    "Contact belongs to different organization"
                )

        # Build update data
        update_data = {}
        if title is not None:
            update_data["title"] = title
        if amount is not None:
            update_data["amount"] = amount
        if currency is not None:
            update_data["currency"] = currency
        if status is not None:
            update_data["status"] = status
        if stage is not None:
            update_data["stage"] = stage
        if contact_id is not None:
            update_data["contact_id"] = contact_id
        if owner_id is not None:
            # Only owner/admin can reassign deals
            if not org_ctx.is_owner_or_admin():
                raise ForbiddenException("Only owner/admin can reassign deals")
            update_data["owner_id"] = owner_id

        # Update deal
        updated_deal = await self.repo.update(deal, **update_data)

        # Log activity for significant changes
        if update_data:
            # Convert all values to JSON-serializable types
            serializable_changes = {}
            for k, v in update_data.items():
                if hasattr(v, "value"):  # Enum
                    serializable_changes[k] = v.value
                else:
                    serializable_changes[k] = str(v)

            await self._log_activity(
                deal_id=deal_id,
                author_id=org_ctx.user_id,
                activity_type=ActivityType.COMMENT,
                payload={"action": "deal_updated", "changes": serializable_changes},
            )

        return updated_deal

    async def delete_deal(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
    ) -> None:
        """
        Delete deal.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID

        Raises:
            NotFoundException: If deal not found
            ForbiddenException: If user can't delete deal
        """
        # Get deal
        deal = await self.get_deal(org_ctx, deal_id)

        # Check permissions
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only delete your own deals")

        # Delete deal
        await self.repo.delete(deal)

    async def change_deal_stage(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        new_stage: DealStage,
    ) -> Deal:
        """
        Change deal stage with validation.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            new_stage: New stage

        Returns:
            Updated deal

        Raises:
            BusinessRuleException: If stage transition is invalid
        """
        deal = await self.get_deal(org_ctx, deal_id)

        # Check permissions
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only modify your own deals")

        # Validate stage transition (business logic)
        if deal.status == DealStatus.WON or deal.status == DealStatus.LOST:
            raise BusinessRuleException(
                "Cannot change stage of closed deal"
            )

        # Update stage
        deal.stage = new_stage
        await self.session.flush()
        await self.session.refresh(deal)

        # Log activity
        await self._log_activity(
            deal_id=deal_id,
            author_id=org_ctx.user_id,
            activity_type=ActivityType.STAGE_CHANGED,
            payload={"new_stage": new_stage.value},
        )

        return deal

    async def close_deal(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        won: bool,
    ) -> Deal:
        """
        Close deal as won or lost.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            won: True if deal won, False if lost

        Returns:
            Updated deal
        """
        deal = await self.get_deal(org_ctx, deal_id)

        # Check permissions
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only modify your own deals")

        # Cannot close already closed deal
        if deal.status in [DealStatus.WON, DealStatus.LOST]:
            raise BusinessRuleException("Deal is already closed")

        # Update status
        deal.status = DealStatus.WON if won else DealStatus.LOST
        await self.session.flush()
        await self.session.refresh(deal)

        # Log activity
        await self._log_activity(
            deal_id=deal_id,
            author_id=org_ctx.user_id,
            activity_type=ActivityType.COMMENT,
            payload={"action": "deal_won" if won else "deal_lost", "amount": float(deal.amount)},
        )

        return deal

    async def _log_activity(
        self,
        deal_id: int,
        author_id: int,
        activity_type: ActivityType,
        payload: dict,
    ) -> None:
        """
        Log activity (internal helper).

        Args:
            deal_id: Deal ID
            author_id: Author user ID
            activity_type: Activity type
            payload: Activity payload
        """
        from src.repositories.activity_repository import ActivityRepository

        activity_repo = ActivityRepository(self.session)
        await activity_repo.log_activity(deal_id, author_id, activity_type, payload)

