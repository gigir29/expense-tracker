"""
Tests for main application
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """
    Test root endpoint returns welcome message
    """
    response = await client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    
    assert "message" in data
    assert "app_name" in data
    assert "version" in data
    assert "environment" in data


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    """
    Test health check endpoint
    """
    response = await client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_api_health_endpoint(client: AsyncClient):
    """
    Test API health check endpoint
    """
    response = await client.get("/api/health")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["status"] == "healthy"
    assert "timestamp" in data


@pytest.mark.asyncio
async def test_404_not_found(client: AsyncClient):
    """
    Test that non-existent endpoints return 404
    """
    response = await client.get("/nonexistent-endpoint")
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_cors_headers(client: AsyncClient):
    """
    Test that CORS headers are present
    """
    response = await client.options(
        "/api/auth/register",
        headers={"Origin": "http://localhost:3000"}
    )
    
    # CORS headers should be present
    assert "access-control-allow-origin" in response.headers

