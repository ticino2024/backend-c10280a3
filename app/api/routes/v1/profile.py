"""User profile endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models.user import User
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.auth import MessageResponse
from app.services.user_service import UserService
from app.utils.dependencies import get_current_active_user


router = APIRouter()


@router.get(
    "",
    response_model=UserResponse,
    summary="Get current user profile",
    description="Get the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile retrieved successfully"},
        401: {"description": "Not authenticated"}
    },
    tags=["Profile"]
)
async def get_profile(
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """Get current user profile.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        User profile
    """
    return UserResponse.model_validate(current_user)


@router.put(
    "",
    response_model=UserResponse,
    summary="Update current user profile",
    description="Update the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile updated successfully"},
        401: {"description": "Not authenticated"},
        409: {"description": "Email already exists"}
    },
    tags=["Profile"]
)
async def update_profile(
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
) -> UserResponse:
    """Update current user profile.
    
    Args:
        update_data: Profile update data
        db: Database session
        current_user: Current authenticated user
        
    Returns:
        Updated user profile
    """
    # Users cannot change their own role
    if update_data.role:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cannot change your own role"
        )
    
    user_service = UserService(db)
    user = await user_service.update_user(current_user.id, update_data)
    return UserResponse.model_validate(user)


@router.post(
    "/avatar",
    response_model=MessageResponse,
    summary="Upload profile avatar",
    description="Upload a profile avatar image (placeholder endpoint)",
    responses={
        200: {"description": "Avatar uploaded successfully"},
        401: {"description": "Not authenticated"}
    },
    tags=["Profile"]
)
async def upload_avatar(
    current_user: User = Depends(get_current_active_user)
) -> MessageResponse:
    """Upload profile avatar.
    
    This is a placeholder endpoint. In a production application,
    this would handle file uploads and storage.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Success message
    """
    # TODO: Implement file upload functionality
    return MessageResponse(
        message="Avatar upload functionality not yet implemented"
    )
