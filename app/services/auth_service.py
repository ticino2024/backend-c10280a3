"""Authentication service for business logic."""

from typing import Optional
from datetime import datetime, timedelta
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.user_repository import UserRepository
from app.db.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse
from app.core.security import verify_password, create_access_token, create_refresh_token, verify_token
from app.core.config import settings
from app.utils.redis_client import redis_client
from app.utils.email import email_service
import secrets


class AuthService:
    """Service for authentication-related business logic."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)
    
    async def login(self, login_data: LoginRequest) -> TokenResponse:
        """Authenticate user and return tokens."""
        # Get user by email
        user = await self.repository.get_by_email(login_data.email)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        # Verify password
        if not verify_password(login_data.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        # Check if user is active
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive"
            )
        
        # Update last login
        await self.repository.update(user.id, {"last_login": datetime.utcnow()})
        
        # Create tokens
        access_token = create_access_token({"sub": user.id, "role": user.role.value})
        refresh_token = create_refresh_token({"sub": user.id})
        
        # Store refresh token in Redis
        await redis_client.set(
            f"refresh_token:{user.id}",
            refresh_token,
            expire=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )
    
    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        """Refresh access token using refresh token."""
        # Verify refresh token
        payload = verify_token(refresh_token, token_type="refresh")
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Check if refresh token exists in Redis
        stored_token = await redis_client.get(f"refresh_token:{user_id}")
        if not stored_token or stored_token != refresh_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        # Get user
        user = await self.repository.get_by_id(user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Create new tokens
        access_token = create_access_token({"sub": user.id, "role": user.role.value})
        new_refresh_token = create_refresh_token({"sub": user.id})
        
        # Update refresh token in Redis
        await redis_client.set(
            f"refresh_token:{user_id}",
            new_refresh_token,
            expire=settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            token_type="bearer"
        )
    
    async def forgot_password(self, email: str) -> bool:
        """Send password reset email."""
        # Get user by email
        user = await self.repository.get_by_email(email)
        
        # Don't reveal if user exists or not
        if not user:
            return True
        
        # Generate reset token
        reset_token = secrets.token_urlsafe(32)
        
        # Store reset token in Redis (expires in 1 hour)
        await redis_client.set(
            f"password_reset:{reset_token}",
            user.id,
            expire=3600
        )
        
        # Send email
        await email_service.send_password_reset_email(user.email, reset_token)
        
        return True
    
    async def reset_password(self, reset_token: str, new_password: str) -> bool:
        """Reset user password using reset token."""
        # Get user ID from Redis
        user_id = await redis_client.get(f"password_reset:{reset_token}")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired reset token"
            )
        
        # Get user
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Import here to avoid circular dependency
        from app.core.security import get_password_hash
        
        # Update password
        password_hash = get_password_hash(new_password)
        await self.repository.update(user_id, {"password_hash": password_hash})
        
        # Delete reset token
        await redis_client.delete(f"password_reset:{reset_token}")
        
        # Invalidate all refresh tokens for this user
        await redis_client.delete(f"refresh_token:{user_id}")
        
        return True
    
    async def logout(self, user_id: str) -> bool:
        """Logout user by invalidating refresh token."""
        await redis_client.delete(f"refresh_token:{user_id}")
        return True
