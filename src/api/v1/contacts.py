"""
Contacts API endpoints.
"""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.database import get_db
from src.schemas.contact import (
    ContactCreate,
    ContactListResponse,
    ContactResponse,
    ContactUpdate,
)
from src.services.contact_service import ContactService

router = APIRouter()


@router.post(
    "/",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create contact",
    description="Create new contact in organization.",
)
async def create_contact(
    data: ContactCreate,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Create new contact."""
    service = ContactService(db)

    contact = await service.create_contact(
        org_ctx=org_ctx,
        name=data.name,
        email=data.email,
        phone=data.phone,
    )

    await db.commit()
    await db.refresh(contact)

    return ContactResponse.model_validate(contact)


@router.get(
    "/",
    response_model=ContactListResponse,
    summary="List contacts",
    description="Get paginated list of contacts in organization.",
)
async def list_contacts(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    owner_id: int | None = Query(None, description="Filter by owner ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> ContactListResponse:
    """List contacts with pagination."""
    service = ContactService(db)

    skip = (page - 1) * page_size
    contacts, total = await service.list_contacts(
        org_ctx=org_ctx,
        skip=skip,
        limit=page_size,
        owner_id=owner_id,
    )

    return ContactListResponse(
        items=[ContactResponse.model_validate(c) for c in contacts],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Get contact",
    description="Get contact by ID.",
)
async def get_contact(
    contact_id: int,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Get contact by ID."""
    service = ContactService(db)

    contact = await service.get_contact(org_ctx, contact_id)

    return ContactResponse.model_validate(contact)


@router.patch(
    "/{contact_id}",
    response_model=ContactResponse,
    summary="Update contact",
    description="Update contact fields.",
)
async def update_contact(
    contact_id: int,
    data: ContactUpdate,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> ContactResponse:
    """Update contact."""
    service = ContactService(db)

    contact = await service.update_contact(
        org_ctx=org_ctx,
        contact_id=contact_id,
        name=data.name,
        email=data.email,
        phone=data.phone,
        owner_id=data.owner_id,
    )

    await db.commit()
    await db.refresh(contact)

    return ContactResponse.model_validate(contact)


@router.delete(
    "/{contact_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete contact",
    description="Delete contact by ID.",
)
async def delete_contact(
    contact_id: int,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete contact."""
    service = ContactService(db)

    await service.delete_contact(org_ctx, contact_id)

    await db.commit()

