"""
Integration tests for deals API.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_deal(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test creating a deal."""
    response = await client.post(
        "/api/v1/deals/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "title": "New Deal",
            "contact_id": test_contact["id"],
            "amount": "50000.00",
            "currency": "USD",
            "status": "new",
            "stage": "qualification",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "New Deal"
    assert data["amount"] == "50000.00"
    assert data["contact_id"] == test_contact["id"]


@pytest.mark.asyncio
async def test_list_deals(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_deal: dict,
):
    """Test listing deals."""
    response = await client.get(
        "/api/v1/deals/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1
    assert any(d["id"] == test_deal["id"] for d in data["items"])


@pytest.mark.asyncio
async def test_get_deal(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_deal: dict,
):
    """Test getting a specific deal."""
    response = await client.get(
        f"/api/v1/deals/{test_deal['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_deal["id"]
    assert data["title"] == test_deal["title"]


@pytest.mark.asyncio
async def test_update_deal(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_deal: dict,
):
    """Test updating a deal."""
    response = await client.patch(
        f"/api/v1/deals/{test_deal['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "title": "Updated Deal Title",
            "amount": "15000.00",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Deal Title"
    assert data["amount"] == "15000.00"


@pytest.mark.asyncio
async def test_change_deal_stage(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_deal: dict,
):
    """Test changing deal stage via update endpoint."""
    response = await client.patch(
        f"/api/v1/deals/{test_deal['id']}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={"stage": "negotiation"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["stage"] == "negotiation"


@pytest.mark.asyncio
async def test_close_deal_won(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_deal: dict,
):
    """Test closing deal as won."""
    response = await client.post(
        f"/api/v1/deals/{test_deal['id']}/close?won=true",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "won"


@pytest.mark.asyncio
async def test_close_deal_lost(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test closing deal as lost."""
    # Create a new deal for this test
    create_response = await client.post(
        "/api/v1/deals/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "title": "Deal to Lose",
            "contact_id": test_contact["id"],
            "amount": "5000.00",
            "currency": "USD",
        },
    )
    deal_id = create_response.json()["id"]

    response = await client.post(
        f"/api/v1/deals/{deal_id}/close?won=false",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "lost"


@pytest.mark.asyncio
async def test_delete_deal(
    client: AsyncClient,
    auth_headers: dict,
    test_organization: dict,
    test_contact: dict,
):
    """Test deleting a deal."""
    # Create a deal to delete
    create_response = await client.post(
        "/api/v1/deals/",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
        json={
            "title": "Deal to Delete",
            "contact_id": test_contact["id"],
            "amount": "1000.00",
            "currency": "USD",
        },
    )
    deal_id = create_response.json()["id"]

    response = await client.delete(
        f"/api/v1/deals/{deal_id}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )

    assert response.status_code == 204

    # Verify deletion
    response = await client.get(
        f"/api/v1/deals/{deal_id}",
        headers={**auth_headers, "X-Organization-Id": str(test_organization["id"])},
    )
    assert response.status_code == 404

