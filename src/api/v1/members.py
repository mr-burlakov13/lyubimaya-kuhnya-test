"""
Organization members API endpoints.
"""
from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.database import get_db
from src.schemas.member import (
    MemberInvite,
    MemberListResponse,
    MemberResponse,
    MemberUpdate,
)
from src.services.member_service import MemberService

router = APIRouter()


@router.get(
    "/",
    response_model=MemberListResponse,
    summary="List organization members",
    description="Get list of organization members.",
)
async def list_members(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> MemberListResponse:
    """List organization members."""
    service = MemberService(db)

    skip = (page - 1) * page_size
    members, total = await service.list_members(org_ctx, skip, page_size)

    return MemberListResponse(
        items=[
            MemberResponse(
                id=m.id,
                organization_id=m.organization_id,
                user_id=m.user_id,
                role=m.role,
                user_email=m.user.email,
                user_name=m.user.name,
            )
            for m in members
        ],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.post(
    "/invite",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Invite member",
    description="Invite user to organization (owner/admin only).",
)
async def invite_member(
    data: MemberInvite,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> MemberResponse:
    """Invite user to organization."""
    service = MemberService(db)

    member = await service.invite_member(org_ctx, data.email, data.role)

    return MemberResponse(
        id=member.id,
        organization_id=member.organization_id,
        user_id=member.user_id,
        role=member.role,
        user_email=member.user.email,
        user_name=member.user.name,
    )


@router.patch(
    "/{user_id}",
    response_model=MemberResponse,
    summary="Update member role",
    description="Update member role (owner/admin only).",
)
async def update_member_role(
    user_id: int = Path(..., description="User ID"),
    data: MemberUpdate = ...,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> MemberResponse:
    """Update member role."""
    service = MemberService(db)

    member = await service.update_member_role(org_ctx, user_id, data.role)

    return MemberResponse(
        id=member.id,
        organization_id=member.organization_id,
        user_id=member.user_id,
        role=member.role,
        user_email=member.user.email,
        user_name=member.user.name,
    )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove member",
    description="Remove member from organization (owner/admin only).",
)
async def remove_member(
    user_id: int = Path(..., description="User ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Remove member from organization."""
    service = MemberService(db)

    await service.remove_member(org_ctx, user_id)

