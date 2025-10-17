"""Test profile endpoints."""

import pytest
from httpx import AsyncClient


class TestProfile:
    """Test profile endpoints."""
    
    async def test_get_profile(self, client: AsyncClient, test_user):
        """Test getting current user profile."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.get("/api/v1/profile", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user["id"]
        assert data["email"] == test_user["email"]
    
    async def test_get_profile_unauthorized(self, client: AsyncClient):
        """Test getting profile without authentication."""
        response = await client.get("/api/v1/profile")
        assert response.status_code == 403
    
    async def test_update_profile(self, client: AsyncClient, test_user):
        """Test updating current user profile."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        update_data = {"name": "Updated Profile Name"}
        
        response = await client.put("/api/v1/profile", headers=headers, json=update_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Profile Name"
    
    async def test_update_profile_unauthorized(self, client: AsyncClient):
        """Test updating profile without authentication."""
        update_data = {"name": "Updated Profile Name"}
        response = await client.put("/api/v1/profile", json=update_data)
        assert response.status_code == 403
