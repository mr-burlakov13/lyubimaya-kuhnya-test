"""
User model.
"""
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.activity import Activity
    from src.models.contact import Contact
    from src.models.deal import Deal
    from src.models.organization_member import OrganizationMember


class User(Base, TimestampMixin):
    """User model."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    memberships: Mapped[list["OrganizationMember"]] = relationship(
        "OrganizationMember",
        back_populates="user",
        cascade="all, delete-orphan",
    )
    owned_contacts: Mapped[list["Contact"]] = relationship(
        "Contact",
        back_populates="owner",
        foreign_keys="Contact.owner_id",
    )
    owned_deals: Mapped[list["Deal"]] = relationship(
        "Deal",
        back_populates="owner",
        foreign_keys="Deal.owner_id",
    )
    activities: Mapped[list["Activity"]] = relationship(
        "Activity",
        back_populates="author",
        foreign_keys="Activity.author_id",
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', name='{self.name}')>"

