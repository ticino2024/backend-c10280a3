"""User profile endpoints."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models.user import User
from app.schemas.profile import ProfileUpdate, ProfileResponse
from app.schemas.user import UserUpdate
from app.services.user_service import UserService
from app.api.deps import get_current_active_user

router = APIRouter()


@router.get(
    "",
    response_model=ProfileResponse,
    summary="Get current user profile",
    description="Get the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile retrieved successfully"},
        401: {"description": "Not authenticated"}
    }
)
async def get_profile(
    current_user: User = Depends(get_current_active_user)
):
    """Get current user's profile."""
    return ProfileResponse.model_validate(current_user)


@router.put(
    "",
    response_model=ProfileResponse,
    summary="Update current user profile",
    description="Update the profile of the currently authenticated user",
    responses={
        200: {"description": "Profile updated successfully"},
        401: {"description": "Not authenticated"},
        400: {"description": "Invalid input data"}
    }
)
async def update_profile(
    profile_data: ProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update current user's profile."""
    # Convert ProfileUpdate to UserUpdate
    update_data = UserUpdate(name=profile_data.name)
    
    user_service = UserService(db)
    updated_user = await user_service.update_user(current_user.id, update_data)
    
    return ProfileResponse.model_validate(updated_user)
