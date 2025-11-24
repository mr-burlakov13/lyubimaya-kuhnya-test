"""
Deal model with status and stage enums.
"""
import enum
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.activity import Activity
    from src.models.contact import Contact
    from src.models.organization import Organization
    from src.models.task import Task
    from src.models.user import User


class DealStatus(str, enum.Enum):
    """Deal status."""

    NEW = "new"
    IN_PROGRESS = "in_progress"
    WON = "won"
    LOST = "lost"


class DealStage(str, enum.Enum):
    """Deal stage in sales funnel."""

    QUALIFICATION = "qualification"
    PROPOSAL = "proposal"
    NEGOTIATION = "negotiation"
    CLOSED = "closed"


class Deal(Base, TimestampMixin):
    """Deal model."""

    __tablename__ = "deals"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    organization_id: Mapped[int] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    contact_id: Mapped[int] = mapped_column(
        ForeignKey("contacts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00"),
    )
    currency: Mapped[str] = mapped_column(
        String(3),
        nullable=False,
        default="USD",
    )
    status: Mapped[DealStatus] = mapped_column(
        Enum(DealStatus, native_enum=False, length=50),
        nullable=False,
        default=DealStatus.NEW,
        index=True,
    )
    stage: Mapped[DealStage] = mapped_column(
        Enum(DealStage, native_enum=False, length=50),
        nullable=False,
        default=DealStage.QUALIFICATION,
        index=True,
    )

    # Relationships
    organization: Mapped["Organization"] = relationship(
        "Organization",
        back_populates="deals",
    )
    contact: Mapped["Contact"] = relationship(
        "Contact",
        back_populates="deals",
    )
    owner: Mapped["User"] = relationship(
        "User",
        back_populates="owned_deals",
        foreign_keys=[owner_id],
    )
    tasks: Mapped[list["Task"]] = relationship(
        "Task",
        back_populates="deal",
        cascade="all, delete-orphan",
    )
    activities: Mapped[list["Activity"]] = relationship(
        "Activity",
        back_populates="deal",
        cascade="all, delete-orphan",
    )

    # Constraints
    __table_args__ = (
        CheckConstraint("amount >= 0", name="check_amount_positive"),
    )

    def __repr__(self) -> str:
        return (
            f"<Deal(id={self.id}, title='{self.title}', "
            f"amount={self.amount}, status='{self.status.value}')>"
        )

