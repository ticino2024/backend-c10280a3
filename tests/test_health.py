"""Test health check endpoints."""

import pytest
from httpx import AsyncClient


class TestHealth:
    """Test health check endpoints."""
    
    async def test_health_check(self, client: AsyncClient):
        """Test basic health check."""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "OK"
    
    async def test_database_health_check(self, client: AsyncClient):
        """Test database health check."""
        response = await client.get("/api/v1/health/db")
        
        assert response.status_code == 200
        data = response.json()
        assert "Database is healthy" in data["message"]
    
    async def test_root_endpoint(self, client: AsyncClient):
        """Test root endpoint."""
        response = await client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "docs" in data
