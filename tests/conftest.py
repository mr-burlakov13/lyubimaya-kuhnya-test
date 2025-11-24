"""
Pytest configuration and fixtures.
"""
import asyncio
from typing import AsyncGenerator, Generator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from src.core.config import settings
from src.core.database import get_db
from src.main import app
from src.models.base import Base

# Test database URL
TEST_DATABASE_URL = str(settings.DATABASE_URL).replace("/crm_db", "/crm_test_db")

# Create test engine
test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)

# Create test session factory
TestSessionLocal = sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create event loop for async tests."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Create test database session."""
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

    # Drop tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Create test client with database session override."""

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac

    app.dependency_overrides.clear()


@pytest.fixture
async def test_user(db_session: AsyncSession) -> dict:
    """Create test user."""
    from src.models.user import User
    from src.core.security import hash_password

    user = User(
        email="test@example.com",
        name="Test User",
        hashed_password=hash_password("testpassword"),
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "password": "testpassword",
    }


@pytest.fixture
async def test_organization(db_session: AsyncSession, test_user: dict) -> dict:
    """Create test organization with owner."""
    from src.models.organization import Organization
    from src.models.organization_member import OrganizationMember, Role

    org = Organization(name="Test Organization")
    db_session.add(org)
    await db_session.flush()

    member = OrganizationMember(
        organization_id=org.id,
        user_id=test_user["id"],
        role=Role.OWNER,
    )
    db_session.add(member)
    await db_session.commit()
    await db_session.refresh(org)

    return {
        "id": org.id,
        "name": org.name,
        "owner_id": test_user["id"],
    }


@pytest.fixture
async def auth_headers(client: AsyncClient, test_user: dict) -> dict:
    """Get authentication headers for test user."""
    response = await client.post(
        "/api/v1/auth/login",
        json={
            "email": test_user["email"],
            "password": test_user["password"],
        },
    )
    assert response.status_code == 200
    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def test_contact(
    db_session: AsyncSession,
    test_organization: dict,
    test_user: dict,
) -> dict:
    """Create test contact."""
    from src.models.contact import Contact

    contact = Contact(
        organization_id=test_organization["id"],
        owner_id=test_user["id"],
        name="Test Contact",
        email="contact@example.com",
        phone="+1234567890",
    )
    db_session.add(contact)
    await db_session.commit()
    await db_session.refresh(contact)

    return {
        "id": contact.id,
        "organization_id": contact.organization_id,
        "owner_id": contact.owner_id,
        "name": contact.name,
        "email": contact.email,
        "phone": contact.phone,
    }


@pytest.fixture
async def test_deal(
    db_session: AsyncSession,
    test_organization: dict,
    test_user: dict,
    test_contact: dict,
) -> dict:
    """Create test deal."""
    from src.models.deal import Deal, DealStage, DealStatus
    from decimal import Decimal

    deal = Deal(
        organization_id=test_organization["id"],
        contact_id=test_contact["id"],
        owner_id=test_user["id"],
        title="Test Deal",
        amount=Decimal("10000.00"),
        currency="USD",
        status=DealStatus.IN_PROGRESS,
        stage=DealStage.PROPOSAL,
    )
    db_session.add(deal)
    await db_session.commit()
    await db_session.refresh(deal)

    return {
        "id": deal.id,
        "organization_id": deal.organization_id,
        "contact_id": deal.contact_id,
        "owner_id": deal.owner_id,
        "title": deal.title,
        "amount": str(deal.amount),
        "currency": deal.currency,
        "status": deal.status.value,
        "stage": deal.stage.value,
    }

