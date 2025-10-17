"""User management endpoints."""

from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.db.session import get_db
from app.db.models.user import User, UserRole
from app.schemas.user import UserCreate, UserUpdate, UserResponse, UserSearchParams
from app.schemas.common import PaginatedResponse, PaginationParams, MessageResponse
from app.services.user_service import UserService
from app.api.deps import get_current_active_user, require_role

router = APIRouter()


@router.get(
    "",
    response_model=PaginatedResponse,
    summary="List all users",
    description="Get a paginated list of all users (admin only)",
    responses={
        200: {"description": "Users retrieved successfully"},
        403: {"description": "Insufficient permissions"}
    }
)
async def list_users(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db)
):
    """List all users with pagination (admin only)."""
    user_service = UserService(db)
    users, total = await user_service.list_users(
        page=page,
        size=size,
        role=role,
        is_active=is_active
    )
    
    # Convert users to response models
    user_responses = [UserResponse.model_validate(user) for user in users]
    
    return PaginatedResponse.create(
        data=user_responses,
        total=total,
        page=page,
        size=size
    )


@router.post(
    "",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
    description="Create a new user (admin only)",
    responses={
        201: {"description": "User created successfully"},
        400: {"description": "Invalid input data"},
        403: {"description": "Insufficient permissions"},
        409: {"description": "User already exists"}
    }
)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db)
):
    """Create a new user (admin only)."""
    user_service = UserService(db)
    user = await user_service.create_user(user_data)
    return user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID",
    description="Get a specific user by ID",
    responses={
        200: {"description": "User retrieved successfully"},
        404: {"description": "User not found"}
    }
)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user by ID."""
    user_service = UserService(db)
    user = await user_service.get_user_by_id(user_id)
    
    if not user:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update user",
    description="Update a user's information",
    responses={
        200: {"description": "User updated successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"},
        409: {"description": "Email already taken"}
    }
)
async def update_user(
    user_id: str,
    update_data: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user information."""
    # Users can only update themselves unless they're admin
    if current_user.id != user_id and current_user.role != UserRole.ADMIN:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
    
    # Only admins can change roles
    if update_data.role and current_user.role != UserRole.ADMIN:
        from fastapi import HTTPException
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can change user roles"
        )
    
    user_service = UserService(db)
    user = await user_service.update_user(user_id, update_data)
    return user


@router.delete(
    "/{user_id}",
    response_model=MessageResponse,
    summary="Delete user",
    description="Soft delete a user (admin only)",
    responses={
        200: {"description": "User deleted successfully"},
        403: {"description": "Insufficient permissions"},
        404: {"description": "User not found"}
    }
)
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: AsyncSession = Depends(get_db)
):
    """Delete user (soft delete, admin only)."""
    user_service = UserService(db)
    await user_service.delete_user(user_id)
    return MessageResponse(message="User deleted successfully")


@router.get(
    "/search",
    response_model=PaginatedResponse,
    summary="Search users",
    description="Search users by name or email",
    responses={
        200: {"description": "Search results retrieved successfully"}
    }
)
async def search_users(
    query: str = Query(..., min_length=1, description="Search query"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(10, ge=1, le=100, description="Page size"),
    role: Optional[UserRole] = Query(None, description="Filter by role"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Search users by name or email."""
    search_params = UserSearchParams(
        query=query,
        role=role,
        is_active=is_active
    )
    
    user_service = UserService(db)
    users, total = await user_service.search_users(
        search_params=search_params,
        page=page,
        size=size
    )
    
    # Convert users to response models
    user_responses = [UserResponse.model_validate(user) for user in users]
    
    return PaginatedResponse.create(
        data=user_responses,
        total=total,
        page=page,
        size=size
    )
