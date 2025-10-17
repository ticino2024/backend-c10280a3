"""Test authentication endpoints."""

import pytest
from httpx import AsyncClient


class TestAuthentication:
    """Test authentication endpoints."""
    
    async def test_register_user(self, client: AsyncClient, sample_user_data):
        """Test user registration."""
        response = await client.post("/api/v1/auth/register", json=sample_user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert data["name"] == sample_user_data["name"]
        assert "id" in data
        assert "password" not in data
        assert "password_hash" not in data
    
    async def test_register_duplicate_email(self, client: AsyncClient, sample_user_data):
        """Test registering with duplicate email."""
        # First registration
        await client.post("/api/v1/auth/register", json=sample_user_data)
        
        # Second registration with same email
        response = await client.post("/api/v1/auth/register", json=sample_user_data)
        assert response.status_code == 409
    
    async def test_register_invalid_password(self, client: AsyncClient):
        """Test registration with invalid password."""
        invalid_data = {
            "email": "test@example.com",
            "name": "Test User",
            "password": "weak"  # Too weak
        }
        response = await client.post("/api/v1/auth/register", json=invalid_data)
        assert response.status_code == 422
    
    async def test_login_success(self, client: AsyncClient, test_user):
        """Test successful login."""
        # test_user fixture already handles registration and login
        assert "access_token" in test_user
        assert "refresh_token" in test_user
        assert test_user["access_token"]
        assert test_user["refresh_token"]
    
    async def test_login_invalid_credentials(self, client: AsyncClient, sample_user_data):
        """Test login with invalid credentials."""
        # Register user first
        await client.post("/api/v1/auth/register", json=sample_user_data)
        
        # Try to login with wrong password
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": sample_user_data["email"], "password": "WrongPassword@123"}
        )
        assert response.status_code == 401
    
    async def test_login_nonexistent_user(self, client: AsyncClient):
        """Test login with non-existent user."""
        response = await client.post(
            "/api/v1/auth/login",
            json={"email": "nonexistent@example.com", "password": "Test@1234"}
        )
        assert response.status_code == 401
    
    async def test_refresh_token(self, client: AsyncClient, test_user):
        """Test token refresh."""
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": test_user["refresh_token"]}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
    
    async def test_refresh_invalid_token(self, client: AsyncClient):
        """Test refresh with invalid token."""
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid_token"}
        )
        assert response.status_code == 401
    
    async def test_logout(self, client: AsyncClient, test_user):
        """Test logout."""
        headers = {"Authorization": f"Bearer {test_user['access_token']}"}
        response = await client.post("/api/v1/auth/logout", headers=headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Logout successful"
