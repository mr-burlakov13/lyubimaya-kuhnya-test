"""
Organization repository.
"""
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.models.organization import Organization
from src.models.organization_member import OrganizationMember, Role
from src.repositories.base import BaseRepository


class OrganizationRepository(BaseRepository[Organization]):
    """Repository for Organization model."""

    def __init__(self, session: AsyncSession):
        super().__init__(Organization, session)

    async def create_with_owner(
        self,
        name: str,
        owner_id: int,
    ) -> Organization:
        """
        Create organization with owner.

        Args:
            name: Organization name
            owner_id: Owner user ID

        Returns:
            Created organization instance
        """
        # Create organization
        organization = await self.create(name=name)

        # Add owner as member
        member = OrganizationMember(
            organization_id=organization.id,
            user_id=owner_id,
            role=Role.OWNER,
        )
        self.session.add(member)
        await self.session.flush()

        return organization

    async def get_user_organizations(self, user_id: int) -> list[Organization]:
        """
        Get all organizations where user is a member.

        Args:
            user_id: User ID

        Returns:
            List of organizations
        """
        result = await self.session.execute(
            select(Organization)
            .join(OrganizationMember)
            .where(OrganizationMember.user_id == user_id)
            .options(selectinload(Organization.members))
        )
        return list(result.scalars().all())

    async def get_member_role(
        self,
        organization_id: int,
        user_id: int,
    ) -> Role | None:
        """
        Get user role in organization.

        Args:
            organization_id: Organization ID
            user_id: User ID

        Returns:
            User role or None if not a member
        """
        result = await self.session.execute(
            select(OrganizationMember.role).where(
                OrganizationMember.organization_id == organization_id,
                OrganizationMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def is_member(
        self,
        organization_id: int,
        user_id: int,
    ) -> bool:
        """
        Check if user is member of organization.

        Args:
            organization_id: Organization ID
            user_id: User ID

        Returns:
            True if user is member, False otherwise
        """
        role = await self.get_member_role(organization_id, user_id)
        return role is not None

    async def add_member(
        self,
        organization_id: int,
        user_id: int,
        role: Role,
    ) -> OrganizationMember:
        """
        Add member to organization.

        Args:
            organization_id: Organization ID
            user_id: User ID
            role: Member role

        Returns:
            Created organization member
        """
        member = OrganizationMember(
            organization_id=organization_id,
            user_id=user_id,
            role=role,
        )
        self.session.add(member)
        await self.session.flush()
        await self.session.refresh(member)
        return member

    async def get_organization_members(
        self,
        organization_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> list[OrganizationMember]:
        """
        Get all members of organization with user info.

        Args:
            organization_id: Organization ID
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of organization members
        """
        stmt = (
            select(OrganizationMember)
            .where(OrganizationMember.organization_id == organization_id)
            .options(selectinload(OrganizationMember.user))
            .offset(skip)
            .limit(limit)
            .order_by(OrganizationMember.id)
        )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_organization_members(
        self,
        organization_id: int,
    ) -> int:
        """
        Count members in organization.

        Args:
            organization_id: Organization ID

        Returns:
            Number of members
        """
        stmt = select(func.count()).select_from(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id
        )

        result = await self.session.execute(stmt)
        return result.scalar() or 0

    async def update_member_role(
        self,
        organization_id: int,
        user_id: int,
        new_role: Role,
    ) -> OrganizationMember | None:
        """
        Update member role.

        Args:
            organization_id: Organization ID
            user_id: User ID
            new_role: New role

        Returns:
            Updated member or None if not found
        """
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id,
        )

        result = await self.session.execute(stmt)
        member = result.scalar_one_or_none()

        if member:
            member.role = new_role
            await self.session.flush()
            await self.session.refresh(member)

        return member

    async def remove_member(
        self,
        organization_id: int,
        user_id: int,
    ) -> bool:
        """
        Remove user from organization.

        Args:
            organization_id: Organization ID
            user_id: User ID

        Returns:
            True if member was removed, False if not found
        """
        stmt = select(OrganizationMember).where(
            OrganizationMember.organization_id == organization_id,
            OrganizationMember.user_id == user_id,
        )

        result = await self.session.execute(stmt)
        member = result.scalar_one_or_none()

        if member:
            await self.session.delete(member)
            await self.session.flush()
            return True

        return False

