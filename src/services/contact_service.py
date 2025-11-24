"""
Contact service with business logic.
"""
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.dependencies import OrganizationContext
from src.core.exceptions import ForbiddenException, NotFoundException
from src.models.contact import Contact
from src.repositories.contact_repository import ContactRepository


class ContactService:
    """Service for contact business logic."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ContactRepository(session)

    async def create_contact(
        self,
        org_ctx: OrganizationContext,
        name: str,
        email: str | None,
        phone: str | None,
    ) -> Contact:
        """
        Create new contact.

        Args:
            org_ctx: Organization context
            name: Contact name
            email: Contact email
            phone: Contact phone

        Returns:
            Created contact
        """
        # Check email uniqueness within organization
        if email:
            existing = await self.repo.get_by_email_in_organization(
                org_ctx.organization_id, email
            )
            if existing:
                from src.core.exceptions import BusinessRuleException

                raise BusinessRuleException(
                    f"Contact with email {email} already exists in this organization"
                )

        # Create contact
        contact = Contact(
            organization_id=org_ctx.organization_id,
            owner_id=org_ctx.user_id,
            name=name,
            email=email,
            phone=phone,
        )

        self.session.add(contact)
        await self.session.flush()
        await self.session.refresh(contact)

        return contact

    async def get_contact(
        self,
        org_ctx: OrganizationContext,
        contact_id: int,
    ) -> Contact:
        """
        Get contact by ID.

        Args:
            org_ctx: Organization context
            contact_id: Contact ID

        Returns:
            Contact

        Raises:
            NotFoundException: If contact not found
            ForbiddenException: If contact belongs to different organization
        """
        contact = await self.repo.get_by_id(contact_id)

        if not contact:
            raise NotFoundException(f"Contact {contact_id} not found")

        if contact.organization_id != org_ctx.organization_id:
            raise ForbiddenException("Contact belongs to different organization")

        return contact

    async def list_contacts(
        self,
        org_ctx: OrganizationContext,
        skip: int = 0,
        limit: int = 100,
        owner_id: int | None = None,
    ) -> tuple[list[Contact], int]:
        """
        List contacts in organization.

        Args:
            org_ctx: Organization context
            skip: Number of records to skip
            limit: Maximum number of records to return
            owner_id: Filter by owner (optional)

        Returns:
            Tuple of (contacts list, total count)
        """
        # Members can only see own contacts
        if not org_ctx.can_manage_resources() and not owner_id:
            owner_id = org_ctx.user_id
        elif not org_ctx.can_manage_resources() and owner_id != org_ctx.user_id:
            raise ForbiddenException("You can only view your own contacts")

        # Get contacts
        if owner_id:
            contacts = await self.repo.get_by_owner(
                org_ctx.organization_id, owner_id, skip, limit
            )
        else:
            contacts = await self.repo.get_by_organization(
                org_ctx.organization_id, skip, limit
            )

        # Get total count
        total = await self.repo.count_by_organization(org_ctx.organization_id)

        return contacts, total

    async def update_contact(
        self,
        org_ctx: OrganizationContext,
        contact_id: int,
        name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        owner_id: int | None = None,
    ) -> Contact:
        """
        Update contact.

        Args:
            org_ctx: Organization context
            contact_id: Contact ID
            name: New name
            email: New email
            phone: New phone
            owner_id: New owner ID

        Returns:
            Updated contact

        Raises:
            NotFoundException: If contact not found
            ForbiddenException: If user can't modify contact
        """
        # Get contact
        contact = await self.get_contact(org_ctx, contact_id)

        # Check permissions
        if not org_ctx.can_modify_resource(contact.owner_id):
            raise ForbiddenException("You can only modify your own contacts")

        # Check email uniqueness if changing email
        if email and email != contact.email:
            existing = await self.repo.get_by_email_in_organization(
                org_ctx.organization_id, email
            )
            if existing and existing.id != contact_id:
                from src.core.exceptions import BusinessRuleException

                raise BusinessRuleException(
                    f"Contact with email {email} already exists in this organization"
                )

        # Update fields
        update_data = {}
        if name is not None:
            update_data["name"] = name
        if email is not None:
            update_data["email"] = email
        if phone is not None:
            update_data["phone"] = phone
        if owner_id is not None:
            # Only owner/admin can reassign contacts
            if not org_ctx.is_owner_or_admin():
                raise ForbiddenException("Only owner/admin can reassign contacts")
            update_data["owner_id"] = owner_id

        # Update contact
        updated_contact = await self.repo.update(contact, **update_data)
        return updated_contact

    async def delete_contact(
        self,
        org_ctx: OrganizationContext,
        contact_id: int,
    ) -> None:
        """
        Delete contact.

        Args:
            org_ctx: Organization context
            contact_id: Contact ID

        Raises:
            NotFoundException: If contact not found
            ForbiddenException: If user can't delete contact
        """
        # Get contact
        contact = await self.get_contact(org_ctx, contact_id)

        # Check permissions
        if not org_ctx.can_modify_resource(contact.owner_id):
            raise ForbiddenException("You can only delete your own contacts")

        # Delete contact
        await self.repo.delete(contact)

