"""
Contact repository.
"""
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.contact import Contact
from src.repositories.base import BaseRepository


class ContactRepository(BaseRepository[Contact]):
    """Repository for Contact model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Contact, session)

    async def get_by_organization(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Contact]:
        """
        Get contacts by organization.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of contacts
        """
        stmt = (
            select(Contact)
            .where(Contact.organization_id == organization_id)
            .offset(skip)
            .limit(limit)
            .order_by(Contact.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_by_organization(self, organization_id: int) -> int:
        """
        Count contacts in organization.

        Args:
            organization_id: Organization ID

        Returns:
            Number of contacts
        """
        stmt = select(func.count()).select_from(Contact).where(
            Contact.organization_id == organization_id
        )
        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def get_by_email_in_organization(
        self,
        organization_id: int,
        email: str,
    ) -> Contact | None:
        """
        Get contact by email within organization.

        Args:
            organization_id: Organization ID
            email: Contact email

        Returns:
            Contact or None
        """
        stmt = select(Contact).where(
            Contact.organization_id == organization_id,
            Contact.email == email,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_owner(
        self,
        organization_id: int,
        owner_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[Contact]:
        """
        Get contacts by owner.

        Args:
            organization_id: Organization ID
            owner_id: Owner user ID
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of contacts
        """
        stmt = (
            select(Contact)
            .where(
                Contact.organization_id == organization_id,
                Contact.owner_id == owner_id,
            )
            .offset(skip)
            .limit(limit)
            .order_by(Contact.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_by_organization(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        owner_id: int | None = None,
    ) -> tuple[list[Contact], int]:
        """
        List contacts in organization with filters.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            search: Search query for name/email
            owner_id: Filter by owner ID

        Returns:
            Tuple of (contacts list, total count)
        """
        query = select(Contact).where(Contact.organization_id == organization_id)

        # Apply filters
        if search:
            search_pattern = f"%{search}%"
            query = query.where(
                or_(
                    Contact.name.ilike(search_pattern),
                    Contact.email.ilike(search_pattern),
                )
            )

        if owner_id is not None:
            query = query.where(Contact.owner_id == owner_id)

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.session.execute(count_query)
        total = total_result.scalar_one()

        # Get paginated results
        query = query.options(selectinload(Contact.owner)).offset(skip).limit(limit)
        result = await self.session.execute(query)
        contacts = list(result.scalars().all())

        return contacts, total

    async def has_active_deals(self, contact_id: int) -> bool:
        """
        Check if contact has any deals.

        Args:
            contact_id: Contact ID

        Returns:
            True if contact has deals, False otherwise
        """
        from src.models.deal import Deal

        result = await self.session.execute(
            select(func.count()).select_from(Deal).where(Deal.contact_id == contact_id)
        )
        count = result.scalar_one()
        return count > 0

    async def create_contact(
        self,
        organization_id: int,
        owner_id: int,
        name: str,
        email: str | None = None,
        phone: str | None = None,
    ) -> Contact:
        """
        Create new contact.

        Args:
            organization_id: Organization ID
            owner_id: Owner user ID
            name: Contact name
            email: Contact email (optional)
            phone: Contact phone (optional)

        Returns:
            Created contact instance
        """
        return await self.create(
            organization_id=organization_id,
            owner_id=owner_id,
            name=name,
            email=email,
            phone=phone,
        )

