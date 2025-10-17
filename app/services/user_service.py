"""User service for business logic."""

from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repositories.user_repository import UserRepository
from app.db.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate, UserSearchParams
from app.core.security import get_password_hash
from app.utils.redis_client import redis_client


class UserService:
    """Service for user-related business logic."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repository = UserRepository(db)
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user."""
        # Check if user already exists
        existing_user = await self.repository.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        
        # Hash password
        password_hash = get_password_hash(user_data.password)
        
        # Create user
        user_dict = user_data.model_dump(exclude={"password"})
        user_dict["password_hash"] = password_hash
        
        user = await self.repository.create(user_dict)
        
        # Invalidate user cache
        await self._invalidate_user_cache(user.id)
        
        return user
    
    async def get_user_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID with caching."""
        # Try to get from cache
        cache_key = f"user:{user_id}"
        cached_user = await redis_client.get_json(cache_key)
        
        if cached_user:
            # Reconstruct User object from cache
            return User(**cached_user)
        
        # Get from database
        user = await self.repository.get_by_id(user_id)
        
        if user:
            # Cache user data
            user_dict = {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "role": user.role.value,
                "is_active": user.is_active,
                "email_verified": user.email_verified,
                "created_at": user.created_at.isoformat() if user.created_at else None,
                "updated_at": user.updated_at.isoformat() if user.updated_at else None,
                "last_login": user.last_login.isoformat() if user.last_login else None,
            }
            await redis_client.set_json(cache_key, user_dict, expire=300)
        
        return user
    
    async def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await self.repository.get_by_email(email)
    
    async def update_user(self, user_id: str, update_data: UserUpdate) -> User:
        """Update user."""
        # Check if user exists
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if email is being changed and if it's already taken
        if update_data.email and update_data.email != user.email:
            existing_user = await self.repository.get_by_email(update_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="Email already taken"
                )
        
        # Update user
        update_dict = update_data.model_dump(exclude_unset=True)
        updated_user = await self.repository.update(user_id, update_dict)
        
        # Invalidate cache
        await self._invalidate_user_cache(user_id)
        
        return updated_user
    
    async def delete_user(self, user_id: str) -> bool:
        """Soft delete user."""
        # Check if user exists
        user = await self.repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Soft delete
        result = await self.repository.delete(user_id)
        
        # Invalidate cache
        await self._invalidate_user_cache(user_id)
        
        return result
    
    async def list_users(
        self,
        page: int = 1,
        size: int = 10,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> tuple[List[User], int]:
        """List users with pagination."""
        skip = (page - 1) * size
        
        users = await self.repository.list_users(
            skip=skip,
            limit=size,
            role=role,
            is_active=is_active
        )
        
        total = await self.repository.count_users(role=role, is_active=is_active)
        
        return users, total
    
    async def search_users(
        self,
        search_params: UserSearchParams,
        page: int = 1,
        size: int = 10
    ) -> tuple[List[User], int]:
        """Search users."""
        skip = (page - 1) * size
        
        users = await self.repository.search_users(
            query=search_params.query,
            skip=skip,
            limit=size,
            role=search_params.role,
            is_active=search_params.is_active
        )
        
        total = await self.repository.count_search_results(
            query=search_params.query,
            role=search_params.role,
            is_active=search_params.is_active
        )
        
        return users, total
    
    async def update_last_login(self, user_id: str) -> None:
        """Update user's last login timestamp."""
        await self.repository.update(user_id, {"last_login": datetime.utcnow()})
        await self._invalidate_user_cache(user_id)
    
    async def _invalidate_user_cache(self, user_id: str) -> None:
        """Invalidate user cache."""
        cache_key = f"user:{user_id}"
        await redis_client.delete(cache_key)
