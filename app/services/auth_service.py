"""Authentication service for business logic."""

from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.db.models.user import User
from app.schemas.user import UserCreate
from app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    verify_token,
    create_password_reset_token,
    verify_password_reset_token,
    get_password_hash,
)
from app.services.user_service import UserService


class AuthService:
    """Authentication service for managing auth operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize auth service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.user_service = UserService(db)
    
    async def register_user(self, user_data: UserCreate) -> User:
        """Register a new user.
        
        Args:
            user_data: User registration data
            
        Returns:
            Created user
        """
        return await self.user_service.create_user(user_data)
    
    async def authenticate_user(
        self,
        email: str,
        password: str
    ) -> Optional[User]:
        """Authenticate a user.
        
        Args:
            email: User email
            password: User password
            
        Returns:
            User if authentication successful, None otherwise
        """
        user = await self.user_service.get_by_email(email)
        
        if not user:
            return None
        
        if not user.is_active:
            return None
        
        if not verify_password(password, user.password_hash):
            return None
        
        # Update last login
        await self.db.execute(
            update(User)
            .where(User.id == user.id)
            .values(last_login=datetime.utcnow())
        )
        await self.db.flush()
        
        return user
    
    async def login(self, email: str, password: str) -> dict:
        """Login user and return tokens.
        
        Args:
            email: User email
            password: User password
            
        Returns:
            Dictionary with access and refresh tokens
            
        Raises:
            HTTPException: If authentication fails
        """
        user = await self.authenticate_user(email, password)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create tokens
        access_token = create_access_token(data={"sub": user.id})
        refresh_token = create_refresh_token(data={"sub": user.id})
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
    
    async def refresh_access_token(self, refresh_token: str) -> dict:
        """Refresh access token.
        
        Args:
            refresh_token: Refresh token
            
        Returns:
            Dictionary with new access and refresh tokens
            
        Raises:
            HTTPException: If token is invalid
        """
        # Verify refresh token
        payload = verify_token(refresh_token, token_type="refresh")
        user_id = payload.get("sub")
        
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Get user
        user = await self.user_service.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Create new tokens
        access_token = create_access_token(data={"sub": user.id})
        new_refresh_token = create_refresh_token(data={"sub": user.id})
        
        return {
            "access_token": access_token,
            "refresh_token": new_refresh_token,
            "token_type": "bearer"
        }
    
    async def request_password_reset(self, email: str) -> str:
        """Request password reset.
        
        Args:
            email: User email
            
        Returns:
            Password reset token
            
        Raises:
            HTTPException: If user not found
        """
        user = await self.user_service.get_by_email(email)
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User with this email does not exist"
            )
        
        # Create password reset token
        reset_token = create_password_reset_token(email)
        
        # TODO: Send email with reset token
        # For now, just return the token
        
        return reset_token
    
    async def reset_password(self, token: str, new_password: str) -> bool:
        """Reset password.
        
        Args:
            token: Password reset token
            new_password: New password
            
        Returns:
            True if password reset successful
            
        Raises:
            HTTPException: If token is invalid or user not found
        """
        # Verify token
        email = verify_password_reset_token(token)
        
        if not email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token"
            )
        
        # Get user
        user = await self.user_service.get_by_email(email)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Update password
        await self.db.execute(
            update(User)
            .where(User.id == user.id)
            .values(password_hash=get_password_hash(new_password))
        )
        
        return True
