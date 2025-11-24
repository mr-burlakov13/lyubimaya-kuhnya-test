"""
Authentication service.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import UnauthorizedException
from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from src.models.organization import Organization
from src.models.user import User
from src.repositories.organization_repository import OrganizationRepository
from src.repositories.user_repository import UserRepository


class AuthService:
    """Authentication service."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.user_repo = UserRepository(session)
        self.org_repo = OrganizationRepository(session)

    async def register(
        self,
        email: str,
        password: str,
        name: str,
        organization_name: str,
    ) -> tuple[User, Organization, str, str]:
        """
        Register new user and create organization.

        Args:
            email: User email
            password: Plain password
            name: User name
            organization_name: Organization name

        Returns:
            Tuple of (user, organization, access_token, refresh_token)

        Raises:
            BusinessRuleException: If email already exists
        """
        # Check if email exists
        if await self.user_repo.email_exists(email):
            from src.core.exceptions import BusinessRuleException

            raise BusinessRuleException(f"Email {email} already registered")

        # Hash password
        hashed_password = hash_password(password)

        # Create user
        user = await self.user_repo.create_user(
            email=email,
            hashed_password=hashed_password,
            name=name,
        )

        # Create organization with user as owner
        organization = await self.org_repo.create_with_owner(
            name=organization_name,
            owner_id=user.id,
        )

        # Commit transaction
        await self.session.commit()

        # Generate tokens
        access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return user, organization, access_token, refresh_token

    async def login(
        self,
        email: str,
        password: str,
    ) -> tuple[User, str, str]:
        """
        Authenticate user and generate tokens.

        Args:
            email: User email
            password: Plain password

        Returns:
            Tuple of (user, access_token, refresh_token)

        Raises:
            UnauthorizedException: If credentials are invalid
        """
        # Get user by email
        user = await self.user_repo.get_by_email(email)
        if not user:
            raise UnauthorizedException("Invalid email or password")

        # Verify password
        if not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password")

        # Generate tokens
        access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return user, access_token, refresh_token

    async def refresh_access_token(self, refresh_token: str) -> str:
        """
        Generate new access token from refresh token.

        Args:
            refresh_token: Refresh token

        Returns:
            New access token

        Raises:
            UnauthorizedException: If refresh token is invalid
        """
        try:
            payload = decode_token(refresh_token)
            token_type = payload.get("type")

            if token_type != "refresh":
                raise UnauthorizedException("Invalid token type")

            user_id = payload.get("sub")
            if not user_id:
                raise UnauthorizedException("Invalid token payload")

            # Verify user exists
            user = await self.user_repo.get_by_id(int(user_id))
            if not user:
                raise UnauthorizedException("User not found")

            # Generate new access token
            access_token = create_access_token(
                data={"sub": str(user.id), "email": user.email}
            )

            return access_token

        except Exception as e:
            raise UnauthorizedException(f"Invalid refresh token: {str(e)}") from e

    async def get_current_user(self, token: str) -> User:
        """
        Get current user from access token.

        Args:
            token: Access token

        Returns:
            Current user

        Raises:
            UnauthorizedException: If token is invalid or user not found
        """
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")

            if not user_id:
                raise UnauthorizedException("Invalid token payload")

            user = await self.user_repo.get_by_id(int(user_id))
            if not user:
                raise UnauthorizedException("User not found")

            return user

        except Exception as e:
            raise UnauthorizedException(f"Could not validate credentials: {str(e)}") from e

