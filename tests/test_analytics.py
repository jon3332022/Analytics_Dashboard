"""
Test analytics event ingestion.
"""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_ingest_single_event(client: AsyncClient):
    """Test ingesting a single analytics event."""
    response = await client.post(
        "/api/v1/events/",
        json={
            "event_type": "page_view",
            "session_id": "test-session-123",
            "user_id": "user-456",
            "page_url": "/home",
            "referrer": "/landing",
            "device_type": "desktop",
            "browser": "Chrome",
            "os": "macOS",
            "event_properties": {
                "custom_field": "value"
            }
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["event_type"] == "page_view"
    assert data["session_id"] == "test-session-123"
    assert "id" in data


@pytest.mark.asyncio
async def test_ingest_batch_events(client: AsyncClient):
    """Test ingesting multiple events in batch."""
    response = await client.post(
        "/api/v1/events/batch",
        json={
            "events": [
                {
                    "event_type": "page_view",
                    "session_id": "session-1",
                    "page_url": "/page1"
                },
                {
                    "event_type": "click",
                    "session_id": "session-1",
                    "page_url": "/page1",
                    "event_properties": {"button": "cta"}
                }
            ]
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert len(data) == 2
    assert data[0]["event_type"] == "page_view"
    assert data[1]["event_type"] == "click"
