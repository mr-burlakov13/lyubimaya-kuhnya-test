"""
Organization schemas.
"""
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from src.models.organization_member import Role


class OrganizationResponse(BaseModel):
    """Organization response schema."""

    id: int
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class OrganizationWithRoleResponse(BaseModel):
    """Organization with user's role."""

    id: int
    name: str
    role: Role
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

