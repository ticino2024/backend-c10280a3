"""User service for business logic."""

from typing import List, Optional
from sqlalchemy import select, update, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.db.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate, UserSearchParams
from app.core.security import get_password_hash


class UserService:
    """User service for managing user operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize user service.
        
        Args:
            db: Database session
        """
        self.db = db
    
    async def create_user(self, user_data: UserCreate) -> User:
        """Create a new user.
        
        Args:
            user_data: User creation data
            
        Returns:
            Created user
            
        Raises:
            HTTPException: If user with email already exists
        """
        # Check if user already exists
        existing_user = await self.get_by_email(user_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User with this email already exists"
            )
        
        # Create new user
        user = User(
            email=user_data.email,
            name=user_data.name,
            password_hash=get_password_hash(user_data.password),
            role=user_data.role or UserRole.USER,
        )
        
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        
        return user
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id, User.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email.
        
        Args:
            email: User email
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def update_user(self, user_id: str, update_data: UserUpdate) -> User:
        """Update user.
        
        Args:
            user_id: User ID
            update_data: Update data
            
        Returns:
            Updated user
            
        Raises:
            HTTPException: If user not found or email already exists
        """
        # Check if user exists
        user = await self.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Check if email is being updated and already exists
        if update_data.email and update_data.email != user.email:
            existing_user = await self.get_by_email(update_data.email)
            if existing_user:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="User with this email already exists"
                )
        
        # Update user fields
        update_dict = update_data.model_dump(exclude_unset=True)
        
        if update_dict:
            await self.db.execute(
                update(User)
                .where(User.id == user_id)
                .values(**update_dict)
            )
            await self.db.flush()
            await self.db.refresh(user)
        
        return user
    
    async def delete_user(self, user_id: str) -> bool:
        """Soft delete user.
        
        Args:
            user_id: User ID
            
        Returns:
            True if deleted successfully
            
        Raises:
            HTTPException: If user not found
        """
        user = await self.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=False)
        )
        
        return True
    
    async def list_users(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[User], int]:
        """List users with pagination.
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (users list, total count)
        """
        # Get total count
        count_result = await self.db.execute(
            select(func.count()).select_from(User).where(User.is_active == True)
        )
        total = count_result.scalar()
        
        # Get users
        result = await self.db.execute(
            select(User)
            .where(User.is_active == True)
            .offset(skip)
            .limit(limit)
            .order_by(User.created_at.desc())
        )
        users = result.scalars().all()
        
        return list(users), total
    
    async def search_users(
        self,
        search_params: UserSearchParams,
        skip: int = 0,
        limit: int = 100
    ) -> tuple[List[User], int]:
        """Search users.
        
        Args:
            search_params: Search parameters
            skip: Number of records to skip
            limit: Maximum number of records to return
            
        Returns:
            Tuple of (users list, total count)
        """
        # Build query
        query = select(User).where(User.is_active == True)
        
        # Apply filters
        if search_params.query:
            search_filter = or_(
                User.name.ilike(f"%{search_params.query}%"),
                User.email.ilike(f"%{search_params.query}%")
            )
            query = query.where(search_filter)
        
        if search_params.role:
            query = query.where(User.role == search_params.role)
        
        if search_params.is_active is not None:
            query = query.where(User.is_active == search_params.is_active)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        count_result = await self.db.execute(count_query)
        total = count_result.scalar()
        
        # Get users
        result = await self.db.execute(
            query.offset(skip).limit(limit).order_by(User.created_at.desc())
        )
        users = result.scalars().all()
        
        return list(users), total
