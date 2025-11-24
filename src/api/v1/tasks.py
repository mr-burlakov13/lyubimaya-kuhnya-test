"""
Tasks API endpoints.
"""
from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext, get_organization_context
from src.core.database import get_db
from src.schemas.task import (
    TaskCreate,
    TaskListResponse,
    TaskResponse,
    TaskUpdate,
)
from src.services.task_service import TaskService

router = APIRouter()


@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create task",
    description="Create new task for a deal.",
)
async def create_task(
    deal_id: int = Query(..., description="Deal ID"),
    data: TaskCreate = ...,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    """Create new task for deal."""
    service = TaskService(db)

    task = await service.create_task(
        org_ctx=org_ctx,
        deal_id=deal_id,
        title=data.title,
        description=data.description,
        due_date=data.due_date,
        is_done=data.is_done,
    )

    await db.commit()
    await db.refresh(task)

    return TaskResponse.model_validate(task)


@router.get(
    "/",
    response_model=TaskListResponse,
    summary="List tasks",
    description="Get paginated list of tasks for a deal.",
)
async def list_tasks(
    deal_id: int = Query(..., description="Deal ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(50, ge=1, le=100, description="Page size"),
    is_done: bool | None = Query(None, description="Filter by completion status"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> TaskListResponse:
    """List tasks for deal with pagination."""
    service = TaskService(db)

    skip = (page - 1) * page_size
    tasks, total = await service.list_tasks(
        org_ctx=org_ctx,
        deal_id=deal_id,
        skip=skip,
        limit=page_size,
        is_done=is_done,
    )

    return TaskListResponse(
        items=[TaskResponse.model_validate(t) for t in tasks],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Get task",
    description="Get task by ID.",
)
async def get_task(
    task_id: int = Path(..., description="Task ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    """Get task by ID."""
    service = TaskService(db)

    task = await service.get_task(org_ctx, task_id)

    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Update task",
    description="Update task fields.",
)
async def update_task(
    task_id: int = Path(..., description="Task ID"),
    data: TaskUpdate = ...,
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    """Update task."""
    service = TaskService(db)

    task = await service.update_task(
        org_ctx=org_ctx,
        task_id=task_id,
        title=data.title,
        description=data.description,
        due_date=data.due_date,
        is_done=data.is_done,
    )

    await db.commit()
    await db.refresh(task)

    return TaskResponse.model_validate(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Delete task by ID.",
)
async def delete_task(
    task_id: int = Path(..., description="Task ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> None:
    """Delete task."""
    service = TaskService(db)

    await service.delete_task(org_ctx, task_id)

    await db.commit()


@router.post(
    "/{task_id}/toggle",
    response_model=TaskResponse,
    summary="Toggle task",
    description="Toggle task completion status.",
)
async def toggle_task(
    task_id: int = Path(..., description="Task ID"),
    org_ctx: OrganizationContext = Depends(get_organization_context),
    db: AsyncSession = Depends(get_db),
) -> TaskResponse:
    """Toggle task completion status."""
    service = TaskService(db)

    task = await service.toggle_task(org_ctx, task_id)

    await db.commit()
    await db.refresh(task)

    return TaskResponse.model_validate(task)

