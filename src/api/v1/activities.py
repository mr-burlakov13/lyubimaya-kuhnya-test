"""
Activities API endpoints.
"""
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.database import get_db
from src.models.activity import ActivityType
from src.schemas.activity import ActivityListResponse, ActivityResponse
from src.services.activity_service import ActivityService

router = APIRouter()


@router.get(
    "/deal/{deal_id}",
    response_model=ActivityListResponse,
    summary="Get deal activities",
    description="Get activity log for a deal.",
)
async def get_deal_activities(
    deal_id: int = Path(..., description="Deal ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    activity_type: ActivityType | None = Query(None, description="Filter by type"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> ActivityListResponse:
    """Get activity log for deal."""
    service = ActivityService(db)

    skip = (page - 1) * page_size
    activities, total = await service.get_deal_activities(
        org_ctx=org_ctx,
        deal_id=deal_id,
        skip=skip,
        limit=page_size,
        activity_type=activity_type,
    )

    return ActivityListResponse(
        items=[ActivityResponse.model_validate(a) for a in activities],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/organization",
    response_model=list[ActivityResponse],
    summary="Get organization activities",
    description="Get recent activities for the organization (managers+ only).",
)
async def get_organization_activities(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of activities"),
    activity_type: ActivityType | None = Query(None, description="Filter by type"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> list[ActivityResponse]:
    """Get recent activities for organization."""
    service = ActivityService(db)

    activities = await service.get_organization_activities(
        org_ctx=org_ctx,
        skip=0,
        limit=limit,
        activity_type=activity_type,
    )

    return [ActivityResponse.model_validate(a) for a in activities]

