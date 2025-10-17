"""User profile endpoint tests."""

import pytest
from httpx import AsyncClient

from app.db.models.user import User


class TestProfileEndpoints:
    """Test user profile endpoints."""
    
    @pytest.mark.asyncio
    async def test_get_profile(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test getting current user profile."""
        response = await client.get(
            "/api/v1/profile",
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email
        assert data["name"] == test_user.name
    
    @pytest.mark.asyncio
    async def test_get_profile_unauthorized(self, client: AsyncClient):
        """Test getting profile without authentication."""
        response = await client.get("/api/v1/profile")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_update_profile(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test updating current user profile."""
        update_data = {
            "name": "Updated Profile Name"
        }
        
        response = await client.put(
            "/api/v1/profile",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
    
    @pytest.mark.asyncio
    async def test_update_profile_email(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test updating profile email."""
        update_data = {
            "email": "newemail@example.com"
        }
        
        response = await client.put(
            "/api/v1/profile",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == update_data["email"]
    
    @pytest.mark.asyncio
    async def test_update_profile_role_fails(
        self,
        client: AsyncClient,
        user_headers: dict
    ):
        """Test that users cannot change their own role."""
        update_data = {
            "role": "admin"
        }
        
        response = await client.put(
            "/api/v1/profile",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_upload_avatar_placeholder(
        self,
        client: AsyncClient,
        user_headers: dict
    ):
        """Test avatar upload placeholder endpoint."""
        response = await client.post(
            "/api/v1/profile/avatar",
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
