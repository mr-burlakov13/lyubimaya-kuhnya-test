"""
Activity model for timeline/audit log.
"""
import enum
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.deal import Deal
    from src.models.user import User


class ActivityType(str, enum.Enum):
    """Activity type."""

    COMMENT = "comment"
    STATUS_CHANGED = "status_changed"
    STAGE_CHANGED = "stage_changed"
    TASK_CREATED = "task_created"
    TASK_COMPLETED = "task_completed"
    SYSTEM = "system"


class Activity(Base, TimestampMixin):
    """Activity model for deal timeline."""

    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    deal_id: Mapped[int] = mapped_column(
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    type: Mapped[ActivityType] = mapped_column(
        Enum(ActivityType, native_enum=False, length=50),
        nullable=False,
        index=True,
    )
    payload: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
    )

    # Relationships
    deal: Mapped["Deal"] = relationship(
        "Deal",
        back_populates="activities",
    )
    author: Mapped["User | None"] = relationship(
        "User",
        back_populates="activities",
        foreign_keys=[author_id],
    )

    def __repr__(self) -> str:
        return (
            f"<Activity(id={self.id}, deal_id={self.deal_id}, "
            f"type='{self.type.value}', author_id={self.author_id})>"
        )

