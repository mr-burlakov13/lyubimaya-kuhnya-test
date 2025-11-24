"""
User repository.
"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.user import User
from src.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository for User model."""

    def __init__(self, session: AsyncSession):
        super().__init__(User, session)

    async def get_by_email(self, email: str) -> User | None:
        """
        Get user by email.

        Args:
            email: User email

        Returns:
            User instance or None if not found
        """
        result = await self.session.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    async def email_exists(self, email: str) -> bool:
        """
        Check if email already exists.

        Args:
            email: Email to check

        Returns:
            True if email exists, False otherwise
        """
        user = await self.get_by_email(email)
        return user is not None

    async def create_user(
        self,
        email: str,
        hashed_password: str,
        name: str,
    ) -> User:
        """
        Create new user.

        Args:
            email: User email
            hashed_password: Hashed password
            name: User name

        Returns:
            Created user instance
        """
        return await self.create(
            email=email,
            hashed_password=hashed_password,
            name=name,
        )

