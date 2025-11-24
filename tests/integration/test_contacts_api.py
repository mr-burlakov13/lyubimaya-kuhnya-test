"""
Integration tests for contacts API.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_contact(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
):
    """Test creating a contact."""
    response = await client.post(
        "/api/v1/contacts/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1234567890",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert data["phone"] == "+1234567890"
    assert data["organization_id"] == test_organization["id"]


@pytest.mark.asyncio
async def test_create_contact_duplicate_email(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test creating contact with duplicate email."""
    response = await client.post(
        "/api/v1/contacts/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "name": "Duplicate Contact",
            "email": test_contact["email"],
            "phone": "+9876543210",
        },
    )

    assert response.status_code == 409


@pytest.mark.asyncio
async def test_list_contacts(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test listing contacts."""
    response = await client.get(
        "/api/v1/contacts/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1
    assert any(c["id"] == test_contact["id"] for c in data["items"])


@pytest.mark.asyncio
async def test_get_contact(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test getting a specific contact."""
    response = await client.get(
        f"/api/v1/contacts/{test_contact['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_contact["id"]
    assert data["name"] == test_contact["name"]
    assert data["email"] == test_contact["email"]


@pytest.mark.asyncio
async def test_update_contact(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test updating a contact."""
    response = await client.patch(
        f"/api/v1/contacts/{test_contact['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "name": "Updated Name",
            "phone": "+9999999999",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["phone"] == "+9999999999"
    assert data["email"] == test_contact["email"]  # Email unchanged


@pytest.mark.asyncio
async def test_delete_contact(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test deleting a contact."""
    response = await client.delete(
        f"/api/v1/contacts/{test_contact['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 204

    # Verify deletion
    response = await client.get(
        f"/api/v1/contacts/{test_contact['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_access_contact_without_org_header(
    client: AsyncClient,
    auth_headers: dict,
    test_contact: dict,
):
    """Test accessing contact without organization header."""
    response = await client.get(
        f"/api/v1/contacts/{test_contact['id']}",
        headers=auth_headers,
    )

    # FastAPI returns 422 for missing required header
    assert response.status_code == 422

