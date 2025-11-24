"""
Organization member schemas.
"""

from pydantic import BaseModel, ConfigDict, EmailStr

from src.models.organization_member import Role


class MemberInvite(BaseModel):
    """Invite new member request."""

    email: EmailStr
    role: Role


class MemberUpdate(BaseModel):
    """Update member role request."""

    role: Role


class MemberResponse(BaseModel):
    """Member response."""

    id: int
    organization_id: int
    user_id: int
    role: Role
    user_email: str
    user_name: str

    model_config = ConfigDict(from_attributes=True)


class MemberListResponse(BaseModel):
    """Paginated member list response."""

    items: list[MemberResponse]
    total: int
    page: int
    page_size: int

