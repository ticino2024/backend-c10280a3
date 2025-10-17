"""Common Pydantic schemas."""

from pydantic import BaseModel, Field
from typing import List, Any, Optional
from datetime import datetime


class ErrorResponse(BaseModel):
    """Standard error response."""
    
    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class PaginationParams(BaseModel):
    """Pagination parameters."""
    
    page: int = Field(1, ge=1, description="Page number")
    size: int = Field(10, ge=1, le=100, description="Page size")


class PaginatedResponse(BaseModel):
    """Paginated response wrapper."""
    
    data: List[Any] = Field(..., description="Response data")
    total: int = Field(..., description="Total number of items")
    page: int = Field(..., description="Current page")
    size: int = Field(..., description="Page size")
    pages: int = Field(..., description="Total number of pages")
    
    @classmethod
    def create(cls, data: List[Any], total: int, page: int, size: int):
        """Create paginated response."""
        pages = (total + size - 1) // size if size > 0 else 0
        return cls(
            data=data,
            total=total,
            page=page,
            size=size,
            pages=pages
        )


class MessageResponse(BaseModel):
    """Simple message response."""
    
    message: str = Field(..., description="Response message")
