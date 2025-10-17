"""User management endpoint tests."""

import pytest
from httpx import AsyncClient

from app.db.models.user import User


class TestUserEndpoints:
    """Test user management endpoints."""
    
    @pytest.mark.asyncio
    async def test_list_users_as_admin(
        self,
        client: AsyncClient,
        test_admin: User,
        admin_headers: dict
    ):
        """Test listing users as admin."""
        response = await client.get(
            "/api/v1/users",
            headers=admin_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data
        assert "page" in data
        assert "size" in data
    
    @pytest.mark.asyncio
    async def test_list_users_as_regular_user(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test listing users as regular user (should fail)."""
        response = await client.get(
            "/api/v1/users",
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_list_users_unauthorized(self, client: AsyncClient):
        """Test listing users without authentication."""
        response = await client.get("/api/v1/users")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_get_user_by_id(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test getting user by ID."""
        response = await client.get(
            f"/api/v1/users/{test_user.id}",
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == test_user.id
        assert data["email"] == test_user.email
    
    @pytest.mark.asyncio
    async def test_get_nonexistent_user(
        self,
        client: AsyncClient,
        user_headers: dict
    ):
        """Test getting nonexistent user."""
        response = await client.get(
            "/api/v1/users/nonexistent-id",
            headers=user_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_create_user_as_admin(
        self,
        client: AsyncClient,
        admin_headers: dict
    ):
        """Test creating user as admin."""
        user_data = {
            "email": "created@example.com",
            "name": "Created User",
            "password": "Created123!@#"
        }
        
        response = await client.post(
            "/api/v1/users",
            json=user_data,
            headers=admin_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == user_data["email"]
        assert data["name"] == user_data["name"]
    
    @pytest.mark.asyncio
    async def test_create_user_as_regular_user(
        self,
        client: AsyncClient,
        user_headers: dict
    ):
        """Test creating user as regular user (should fail)."""
        user_data = {
            "email": "created@example.com",
            "name": "Created User",
            "password": "Created123!@#"
        }
        
        response = await client.post(
            "/api/v1/users",
            json=user_data,
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_update_own_user(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test updating own user profile."""
        update_data = {
            "name": "Updated Name"
        }
        
        response = await client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == update_data["name"]
    
    @pytest.mark.asyncio
    async def test_update_other_user_as_regular_user(
        self,
        client: AsyncClient,
        test_admin: User,
        user_headers: dict
    ):
        """Test updating other user as regular user (should fail)."""
        update_data = {
            "name": "Hacked Name"
        }
        
        response = await client.put(
            f"/api/v1/users/{test_admin.id}",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_update_user_role_as_regular_user(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test updating user role as regular user (should fail)."""
        update_data = {
            "role": "admin"
        }
        
        response = await client.put(
            f"/api/v1/users/{test_user.id}",
            json=update_data,
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_delete_user_as_admin(
        self,
        client: AsyncClient,
        test_user: User,
        admin_headers: dict
    ):
        """Test deleting user as admin."""
        response = await client.delete(
            f"/api/v1/users/{test_user.id}",
            headers=admin_headers
        )
        
        assert response.status_code == 204
    
    @pytest.mark.asyncio
    async def test_delete_user_as_regular_user(
        self,
        client: AsyncClient,
        test_admin: User,
        user_headers: dict
    ):
        """Test deleting user as regular user (should fail)."""
        response = await client.delete(
            f"/api/v1/users/{test_admin.id}",
            headers=user_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_search_users(
        self,
        client: AsyncClient,
        test_user: User,
        user_headers: dict
    ):
        """Test searching users."""
        response = await client.get(
            "/api/v1/users/search?query=Test",
            headers=user_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "total" in data
