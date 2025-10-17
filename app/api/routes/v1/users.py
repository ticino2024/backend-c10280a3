"""User management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import math

from app.db.session import get_db
from app.db.models.user import User, UserRole
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserSearchParams,
)
from app.schemas.common import PaginationParams, PaginatedResponse
from app.services.user_service import UserService
from app.utils.dependencies import get_current_active_user, require_role


router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse,
    summary="List users",
    description="Get paginated list of all users (admin only)",
    responses={
        200: {"description": "Users retrieved successfully"},
        403: {"description": "Insufficient permissions"}
    },
    tags=["Users"]
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
) -> PaginatedResponse:
    """List all users with pagination.
    
    Args:
        page: Page number
        size: Page size
        db: Database session
        current_user: Current authenticated admin user
        
    Returns:
        Paginated list of users
    """
    pagination = PaginationParams(page=page, size=size)
    user_service = UserService(db)
    
    users, total = await user_service.list_users(
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return PaginatedResponse(
        data=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total > 0 else 0
    )


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create user",
    description="Create a new user (admin only)",
    responses={
        201: {"description": "User created successfully"},
        403: {"description": "Insufficient permissions"},
        409: {"description": "User already exists"}
    },
    tags=["Users"]
)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
) -> UserResponse:
    """Create a new user.
    
    Args:
        user_data: User creation data
        db: Database session
        current_user: Current authenticated admin user
        
    Returns:
        Created user
    """
    user_service = UserService(db)
    user = await user_service.create_user(user_data)
    return UserResponse.model_validate(user)


@router.get(
    "/search",
    response_model=PaginatedResponse,
    summary="Search users",
    description="Search users by name, email, or other criteria",
    responses={
        200: {"description": "Search results retrieved successfully"}
    },
    tags=["Users"]
)
async def search_users(
    query: str = Query(None, description="Search query"),
    role: UserRole = Query(None, description="Filter by role"),
    is_active: bool = Query(None, description="Filter by active status"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> PaginatedResponse:
    """Search users.
    
    Args:
        query: Search query
        role: Filter by role
        is_active: Filter by active status
        page: Page number
        size: Page size
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Paginated search results
    """
    pagination = PaginationParams(page=page, size=size)
    search_params = UserSearchParams(query=query, role=role, is_active=is_active)
    
    user_service = UserService(db)
    users, total = await user_service.search_users(
        search_params=search_params,
        skip=pagination.skip,
        limit=pagination.limit
    )
    
    return PaginatedResponse(
        data=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        size=size,
        pages=math.ceil(total / size) if total > 0 else 0
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Get user details by user ID",
    responses={
        200: {"description": "User retrieved successfully"},
        404: {"description": "User not found"}
    },
    tags=["Users"]
)
async def get_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """Get user by ID.
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        User details
    """
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update user information",
    responses={
        200: {"description": "User updated successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"},
        409: {"description": "Email already exists"}
    },
    tags=["Users"]
)
async def update_user(
    user_id: str,
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """Update user.
    
    Args:
        user_id: User ID
        update_data: Update data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Updated user
    """
    # Only allow admins to update other users or users to update themselves
    if current_user.role != UserRole.ADMIN and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Only admins can change roles
    if update_data.role and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can change user roles"
        )
    
    user_service = UserService(db)
    user = await user_service.update_user(user_id, update_data)
    return UserResponse.model_validate(user)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    description="Soft delete user (admin only)",
    responses={
        204: {"description": "User deleted successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"}
    },
    tags=["Users"]
)
async def delete_user(
    user_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN))
) -> None:
    """Delete user (soft delete).
    
    Args:
        user_id: User ID
        db: Database session
        current_user: Current authenticated admin user
    """
    user_service = UserService(db)
    await user_service.delete_user(user_id)
