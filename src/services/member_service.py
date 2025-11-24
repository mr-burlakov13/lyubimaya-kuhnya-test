"""
Organization member service.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.exceptions import (
    BusinessRuleException,
    ForbiddenException,
    NotFoundException,
)
from src.models.organization_member import OrganizationMember, Role
from src.repositories.organization_repository import OrganizationRepository
from src.repositories.user_repository import UserRepository


class MemberService:
    """Service for organization member management."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.org_repo = OrganizationRepository(session)
        self.user_repo = UserRepository(session)

    async def list_members(
        self,
        org_ctx: OrganizationContext,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[OrganizationMember], int]:
        """
        List organization members.

        Args:
            org_ctx: Organization context
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            Tuple of (members list, total count)
        """
        members = await self.org_repo.get_organization_members(
            org_ctx.organization_id, skip, limit
        )
        total = await self.org_repo.count_organization_members(org_ctx.organization_id)

        return members, total

    async def invite_member(
        self,
        org_ctx: OrganizationContext,
        email: str,
        role: Role,
    ) -> OrganizationMember:
        """
        Invite user to organization.

        Args:
            org_ctx: Organization context
            email: User email to invite
            role: Role to assign

        Returns:
            Created organization member

        Raises:
            ForbiddenException: If user doesn't have permission
            NotFoundException: If user not found
            BusinessRuleException: If user is already a member
        """
        # Only owner/admin can invite members
        if not org_ctx.is_owner_or_admin():
            raise ForbiddenException("Only owner/admin can invite members")

        # Find user by email
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise NotFoundException(f"User with email {email} not found")

        # Check if already a member
        is_member = await self.org_repo.is_member(org_ctx.organization_id, user.id)
        if is_member:
            raise BusinessRuleException(
                f"User {email} is already a member of this organization"
            )

        # Only owner can add other owners
        if role == Role.OWNER and org_ctx.role != Role.OWNER:
            raise ForbiddenException("Only owner can add other owners")

        # Add member
        member = await self.org_repo.add_member(
            org_ctx.organization_id, user.id, role
        )

        await self.session.commit()
        await self.session.refresh(member)

        # Load user relationship
        await self.session.refresh(member, ["user"])

        return member

    async def update_member_role(
        self,
        org_ctx: OrganizationContext,
        user_id: int,
        new_role: Role,
    ) -> OrganizationMember:
        """
        Update member role.

        Args:
            org_ctx: Organization context
            user_id: User ID to update
            new_role: New role

        Returns:
            Updated member

        Raises:
            ForbiddenException: If user doesn't have permission
            NotFoundException: If member not found
            BusinessRuleException: If validation fails
        """
        # Only owner/admin can update roles
        if not org_ctx.is_owner_or_admin():
            raise ForbiddenException("Only owner/admin can update member roles")

        # Cannot change own role
        if user_id == org_ctx.user_id:
            raise BusinessRuleException("Cannot change your own role")

        # Get current member
        current_role = await self.org_repo.get_member_role(
            org_ctx.organization_id, user_id
        )
        if not current_role:
            raise NotFoundException("Member not found")

        # Only owner can change owner role or assign owner role
        if (current_role == Role.OWNER or new_role == Role.OWNER) and org_ctx.role != Role.OWNER:
            raise ForbiddenException("Only owner can change owner role")

        # Update role
        member = await self.org_repo.update_member_role(
            org_ctx.organization_id, user_id, new_role
        )

        if not member:
            raise NotFoundException("Member not found")

        await self.session.commit()
        await self.session.refresh(member, ["user"])

        return member

    async def remove_member(
        self,
        org_ctx: OrganizationContext,
        user_id: int,
    ) -> None:
        """
        Remove member from organization.

        Args:
            org_ctx: Organization context
            user_id: User ID to remove

        Raises:
            ForbiddenException: If user doesn't have permission
            NotFoundException: If member not found
            BusinessRuleException: If validation fails
        """
        # Only owner/admin can remove members
        if not org_ctx.is_owner_or_admin():
            raise ForbiddenException("Only owner/admin can remove members")

        # Cannot remove yourself
        if user_id == org_ctx.user_id:
            raise BusinessRuleException("Cannot remove yourself from organization")

        # Get member role
        member_role = await self.org_repo.get_member_role(
            org_ctx.organization_id, user_id
        )
        if not member_role:
            raise NotFoundException("Member not found")

        # Only owner can remove other owners
        if member_role == Role.OWNER and org_ctx.role != Role.OWNER:
            raise ForbiddenException("Only owner can remove other owners")

        # Remove member
        removed = await self.org_repo.remove_member(org_ctx.organization_id, user_id)

        if not removed:
            raise NotFoundException("Member not found")

        await self.session.commit()

