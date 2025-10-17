"""User repository for database operations."""

from typing import List, Optional
from sqlalchemy import select, update, delete, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.user import User, UserRole


class UserRepository:
    """Repository for user database operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, user_data: dict) -> User:
        """Create a new user."""
        user = User(**user_data)
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def update(self, user_id: str, update_data: dict) -> Optional[User]:
        """Update user."""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(**update_data)
        )
        await self.session.flush()
        return await self.get_by_id(user_id)
    
    async def delete(self, user_id: str) -> bool:
        """Soft delete user."""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=False)
        )
        await self.session.flush()
        return True
    
    async def hard_delete(self, user_id: str) -> bool:
        """Hard delete user (permanent)."""
        await self.session.execute(
            delete(User).where(User.id == user_id)
        )
        await self.session.flush()
        return True
    
    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        """List users with pagination and filters."""
        query = select(User)
        
        # Apply filters
        if role is not None:
            query = query.where(User.role == role)
        if is_active is not None:
            query = query.where(User.is_active == is_active)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await self.session.execute(query)
        return list(result.scalars().all())
    
    async def count_users(
        self,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """Count users with filters."""
        query = select(func.count(User.id))
        
        # Apply filters
        if role is not None:
            query = query.where(User.role == role)
        if is_active is not None:
            query = query.where(User.is_active == is_active)
        
        result = await self.session.execute(query)
        return result.scalar_one()
    
    async def search_users(
        self,
        query: str,
        skip: int = 0,
        limit: int = 100,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> List[User]:
        """Search users by name or email."""
        search_query = select(User).where(
            or_(
                User.name.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%")
            )
        )
        
        # Apply filters
        if role is not None:
            search_query = search_query.where(User.role == role)
        if is_active is not None:
            search_query = search_query.where(User.is_active == is_active)
        
        # Apply pagination
        search_query = search_query.offset(skip).limit(limit)
        
        result = await self.session.execute(search_query)
        return list(result.scalars().all())
    
    async def count_search_results(
        self,
        query: str,
        role: Optional[UserRole] = None,
        is_active: Optional[bool] = None
    ) -> int:
        """Count search results."""
        search_query = select(func.count(User.id)).where(
            or_(
                User.name.ilike(f"%{query}%"),
                User.email.ilike(f"%{query}%")
            )
        )
        
        # Apply filters
        if role is not None:
            search_query = search_query.where(User.role == role)
        if is_active is not None:
            search_query = search_query.where(User.is_active == is_active)
        
        result = await self.session.execute(search_query)
        return result.scalar_one()
