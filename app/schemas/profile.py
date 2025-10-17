"""Profile Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import Optional


class ProfileUpdate(BaseModel):
    """Schema for updating user profile."""
    
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="User full name")


class ProfileResponse(BaseModel):
    """Schema for profile response (extends UserResponse)."""
    
    id: str = Field(..., description="User ID")
    email: str = Field(..., description="User email")
    name: str = Field(..., description="User name")
    role: str = Field(..., description="User role")
    is_active: bool = Field(..., description="User active status")
    email_verified: bool = Field(..., description="Email verification status")
    
    class Config:
        from_attributes = True
