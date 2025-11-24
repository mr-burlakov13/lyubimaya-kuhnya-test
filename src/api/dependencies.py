"""
FastAPI dependencies for authentication and authorization.
"""
from fastapi import Depends, Header
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_db
from src.core.exceptions import ForbiddenException
from src.models.organization_member import Role
from src.models.user import User
from src.repositories.organization_repository import OrganizationRepository
from src.services.auth_service import AuthService

# OAuth2 scheme for Swagger UI
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user from JWT token.

    Args:
        credentials: HTTP Bearer credentials
        db: Database session

    Returns:
        Current user

    Raises:
        UnauthorizedException: If token is invalid or user not found
    """
    token = credentials.credentials
    auth_service = AuthService(db)
    return await auth_service.get_current_user(token)


class OrganizationContext:
    """Organization context with user and role."""

    def __init__(
        self,
        organization_id: int,
        user_id: int,
        role: Role,
    ):
        self.organization_id = organization_id
        self.user_id = user_id
        self.role = role

    def is_owner_or_admin(self) -> bool:
        """Check if user is owner or admin."""
        return self.role in [Role.OWNER, Role.ADMIN]

    def can_manage_resources(self) -> bool:
        """Check if user can manage resources (not member)."""
        return self.role in [Role.OWNER, Role.ADMIN, Role.MANAGER]

    def can_modify_resource(self, resource_owner_id: int) -> bool:
        """Check if user can modify specific resource."""
        # Owner/admin/manager can modify any resource
        if self.can_manage_resources():
            return True
        # Member can only modify own resources
        return self.user_id == resource_owner_id


async def get_organization_context(
    organization_id: int = Header(..., alias="X-Organization-Id"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> OrganizationContext:
    """
    Get organization context with user role.

    Args:
        organization_id: Organization ID from header
        current_user: Current authenticated user
        db: Database session

    Returns:
        Organization context

    Raises:
        ForbiddenException: If user is not member of organization
    """
    org_repo = OrganizationRepository(db)

    # Check if user is member of organization
    role = await org_repo.get_member_role(organization_id, current_user.id)
    if not role:
        raise ForbiddenException(
            f"User is not a member of organization {organization_id}"
        )

    return OrganizationContext(
        organization_id=organization_id,
        user_id=current_user.id,
        role=role,
    )


def require_role(*required_roles: Role):
    """
    Dependency to require specific roles.

    Usage:
        @router.post("/members")
        async def add_member(
            org_ctx: OrganizationContext = Depends(require_role(Role.OWNER, Role.ADMIN))
        ):
            ...
    """

    async def role_checker(
        org_ctx: OrganizationContext = Depends(get_organization_context),
    ) -> OrganizationContext:
        if org_ctx.role not in required_roles:
            raise ForbiddenException(
                f"This action requires one of roles: {[r.value for r in required_roles]}"
            )
        return org_ctx

    return role_checker

