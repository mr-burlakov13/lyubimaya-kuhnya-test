"""
Deals API endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.database import get_db
from src.models.deal import DealStage, DealStatus
from src.schemas.deal import (
    DealCreate,
    DealListResponse,
    DealResponse,
    DealUpdate,
)
from src.services.deal_service import DealService

router = APIRouter()


@router.post(
    "/",
    response_model=DealResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create deal",
    description="Create new deal for a contact.",
)
async def create_deal(
    data: DealCreate,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealResponse:
    """Create new deal."""
    service = DealService(db)

    deal = await service.create_deal(
        org_ctx=org_ctx,
        contact_id=data.contact_id,
        title=data.title,
        amount=data.amount,
        currency=data.currency,
        status=data.status,
        stage=data.stage,
    )

    await db.commit()
    await db.refresh(deal)

    return DealResponse.model_validate(deal)


@router.get(
    "/",
    response_model=DealListResponse,
    summary="List deals",
    description="Get paginated list of deals with filters.",
)
async def list_deals(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    status: DealStatus | None = Query(None, description="Filter by status"),
    stage: DealStage | None = Query(None, description="Filter by stage"),
    owner_id: int | None = Query(None, description="Filter by owner ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealListResponse:
    """List deals with pagination and filters."""
    service = DealService(db)

    skip = (page - 1) * page_size
    deals, total = await service.list_deals(
        org_ctx=org_ctx,
        skip=skip,
        limit=page_size,
        status=status,
        stage=stage,
        owner_id=owner_id,
    )

    return DealListResponse(
        items=[DealResponse.model_validate(d) for d in deals],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{deal_id}",
    response_model=DealResponse,
    summary="Get deal",
    description="Get deal by ID.",
)
async def get_deal(
    deal_id: int,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealResponse:
    """Get deal by ID."""
    service = DealService(db)

    deal = await service.get_deal(org_ctx, deal_id)

    return DealResponse.model_validate(deal)


@router.patch(
    "/{deal_id}",
    response_model=DealResponse,
    summary="Update deal",
    description="Update deal fields.",
)
async def update_deal(
    deal_id: int,
    data: DealUpdate,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealResponse:
    """Update deal."""
    service = DealService(db)

    deal = await service.update_deal(
        org_ctx=org_ctx,
        deal_id=deal_id,
        title=data.title,
        amount=data.amount,
        currency=data.currency,
        status=data.status,
        stage=data.stage,
        owner_id=data.owner_id,
        contact_id=data.contact_id,
    )

    await db.commit()
    await db.refresh(deal)

    return DealResponse.model_validate(deal)


@router.delete(
    "/{deal_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete deal",
    description="Delete deal by ID.",
)
async def delete_deal(
    deal_id: int,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete deal."""
    service = DealService(db)

    await service.delete_deal(org_ctx, deal_id)

    await db.commit()


@router.post(
    "/{deal_id}/close",
    response_model=DealResponse,
    summary="Close deal",
    description="Close deal as won or lost.",
)
async def close_deal(
    deal_id: int,
    won: bool = Query(..., description="True if won, False if lost"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealResponse:
    """Close deal as won or lost."""
    service = DealService(db)

    deal = await service.close_deal(org_ctx, deal_id, won)

    await db.commit()
    await db.refresh(deal)

    return DealResponse.model_validate(deal)


@router.patch(
    "/{deal_id}/stage",
    response_model=DealResponse,
    summary="Change deal stage",
    description="Move deal to different stage.",
)
async def change_stage(
    deal_id: int,
    stage: DealStage = Query(..., description="New stage"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> DealResponse:
    """Change deal stage."""
    service = DealService(db)

    deal = await service.change_deal_stage(org_ctx, deal_id, stage)

    await db.commit()
    await db.refresh(deal)

    return DealResponse.model_validate(deal)

