"""Test user management endpoints."""

import pytest
from httpx import AsyncClient


class TestUserManagement:
    """Test user management endpoints."""
    
    async def test_get_user_by_id(self, client: AsyncClient, test_user):
        """Test getting user by ID."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.get(f"/api/v1/users/{test_user['id']}", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user["id"]
        assert data["email"] == test_user["email"]
    
    async def test_get_user_unauthorized(self, client: AsyncClient, test_user):
        """Test getting user without authentication."""
        response = await client.get(f"/api/v1/users/{test_user['id']}")
        assert response.status_code == 403
    
    async def test_get_nonexistent_user(self, client: AsyncClient, test_user):
        """Test getting non-existent user."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.get("/api/v1/users/nonexistent-id", headers=headers)
        assert response.status_code == 404
    
    async def test_update_user(self, client: AsyncClient, test_user):
        """Test updating user."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        update_data = {"name": "Updated Name"}
        
        response = await client.put(
            f"/api/v1/users/{test_user['id']}",
            headers=headers,
            json=update_data
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
    
    async def test_update_other_user_forbidden(self, client: AsyncClient, test_user):
        """Test updating another user (non-admin)."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        update_data = {"name": "Updated Name"}
        
        response = await client.put(
            "/api/v1/users/other-user-id",
            headers=headers,
            json=update_data
        )
        
        assert response.status_code == 403
    
    async def test_list_users_admin(self, client: AsyncClient, test_admin):
        """Test listing users as admin."""
        headers = {"Authorization": f"Bearer {test_admin['access_token']}"}
        response = await client.get("/api/v1/users", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
    
    async def test_list_users_non_admin(self, client: AsyncClient, test_user):
        """Test listing users as non-admin."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.get("/api/v1/users", headers=headers)
        
        assert response.status_code == 403
    
    async def test_delete_user_admin(self, client: AsyncClient, test_admin, test_user):
        """Test deleting user as admin."""
        headers = {"Authorization": f"Bearer {test_admin['access_token']}"}
        response = await client.delete(f"/api/v1/users/{test_user['id']}", headers=headers)
        
        assert response.status_code == 200
    
    async def test_delete_user_non_admin(self, client: AsyncClient, test_user):
        """Test deleting user as non-admin."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.delete("/api/v1/users/some-user-id", headers=headers)
        
        assert response.status_code == 403
    
    async def test_search_users(self, client: AsyncClient, test_user):
        """Test searching users."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.get("/api/v1/users/search?query=test", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data
