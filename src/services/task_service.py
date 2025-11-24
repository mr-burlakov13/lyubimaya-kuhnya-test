"""
Task service with business logic.
"""
from datetime import date

from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.exceptions import BusinessRuleException, ForbiddenException, NotFoundException
from src.models.task import Task
from src.repositories.deal_repository import DealRepository
from src.repositories.task_repository import TaskRepository


class TaskService:
    """Service for task business logic."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = TaskRepository(session)
        self.deal_repo = DealRepository(session)

    async def create_task(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        title: str,
        description: str | None = None,
        due_date: date | None = None,
        is_done: bool = False,
    ) -> Task:
        """
        Create new task for deal.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            title: Task title
            description: Task description
            due_date: Due date
            is_done: Completion status

        Returns:
            Created task

        Raises:
            NotFoundException: If deal not found
            ForbiddenException: If deal belongs to different organization
            BusinessRuleException: If validation fails
        """
        # Validate deal exists and belongs to organization
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal:
            raise NotFoundException(f"Deal {deal_id} not found")

        if deal.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Deal belongs to different organization")

        # Check permissions
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only create tasks for your own deals")

        # Validate due date
        if due_date and due_date < date.today():
            raise BusinessRuleException("Due date cannot be in the past")

        # Create task
        task = Task(
            deal_id=deal_id,
            title=title,
            description=description,
            due_date=due_date,
            is_done=is_done,
        )

        self.session.add(task)
        await self.session.flush()
        await self.session.refresh(task)

        return task

    async def get_task(
        self,
        org_ctx: OrganizationContext,
        task_id: int,
    ) -> Task:
        """
        Get task by ID.

        Args:
            org_ctx: Organization context
            task_id: Task ID

        Returns:
            Task

        Raises:
            NotFoundException: If task not found
            ForbiddenException: If task's deal belongs to different organization
        """
        task = await self.repo.get_by_id(task_id)

        if not task:
            raise NotFoundException(f"Task {task_id} not found")

        # Validate through deal
        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not deal or deal.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Task belongs to different organization")

        return task

    async def list_tasks(
        self,
        org_ctx: OrganizationContext,
        deal_id: int,
        skip: int = 0,
        limit: int = 100,
        is_done: bool | None = None,
    ) -> tuple[list[Task], int]:
        """
        List tasks for deal.

        Args:
            org_ctx: Organization context
            deal_id: Deal ID
            skip: Number of records to skip
            limit: Maximum number of records to return
            is_done: Filter by completion status

        Returns:
            Tuple of (tasks list, total count)

        Raises:
            NotFoundException: If deal not found
            ForbiddenException: If user doesn't have access
        """
        # Validate deal access
        deal = await self.deal_repo.get_by_id(deal_id)
        if not deal:
            raise NotFoundException(f"Deal {deal_id} not found")

        if deal.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Deal belongs to different organization")

        # Members can only see tasks for their own deals
        if not org_ctx.can_manage_resources() and deal.owner_id != org_ctx.user_id:
            raise ForbiddenException("You can only view tasks for your own deals")

        # Get tasks
        tasks = await self.repo.get_by_deal(deal_id, skip, limit, is_done)
        total = await self.repo.count_by_deal(deal_id, is_done)

        return tasks, total

    async def update_task(
        self,
        org_ctx: OrganizationContext,
        task_id: int,
        title: str | None = None,
        description: str | None = None,
        due_date: date | None = None,
        is_done: bool | None = None,
    ) -> Task:
        """
        Update task.

        Args:
            org_ctx: Organization context
            task_id: Task ID
            title: New title
            description: New description
            due_date: New due date
            is_done: New completion status

        Returns:
            Updated task

        Raises:
            NotFoundException: If task not found
            ForbiddenException: If user can't modify task
            BusinessRuleException: If validation fails
        """
        # Get task
        task = await self.get_task(org_ctx, task_id)

        # Check permissions through deal
        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only modify tasks for your own deals")

        # Validate due date
        if due_date and due_date < date.today():
            raise BusinessRuleException("Due date cannot be in the past")

        # Build update data
        update_data = {}
        if title is not None:
            update_data["title"] = title
        if description is not None:
            update_data["description"] = description
        if due_date is not None:
            update_data["due_date"] = due_date
        if is_done is not None:
            update_data["is_done"] = is_done

        # Update task
        updated_task = await self.repo.update(task, **update_data)
        return updated_task

    async def delete_task(
        self,
        org_ctx: OrganizationContext,
        task_id: int,
    ) -> None:
        """
        Delete task.

        Args:
            org_ctx: Organization context
            task_id: Task ID

        Raises:
            NotFoundException: If task not found
            ForbiddenException: If user can't delete task
        """
        # Get task
        task = await self.get_task(org_ctx, task_id)

        # Check permissions through deal
        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only delete tasks for your own deals")

        # Delete task
        await self.repo.delete(task)

    async def toggle_task(
        self,
        org_ctx: OrganizationContext,
        task_id: int,
    ) -> Task:
        """
        Toggle task completion status.

        Args:
            org_ctx: Organization context
            task_id: Task ID

        Returns:
            Updated task
        """
        task = await self.get_task(org_ctx, task_id)

        # Check permissions
        deal = await self.deal_repo.get_by_id(task.deal_id)
        if not org_ctx.can_modify_resource(deal.owner_id):
            raise ForbiddenException("You can only toggle tasks for your own deals")

        # Toggle status
        task.is_done = not task.is_done
        await self.session.flush()
        await self.session.refresh(task)

        return task

