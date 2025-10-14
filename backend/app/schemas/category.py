"""
Category schemas for request/response validation
"""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator

# ============================================
# BASE SCHEMAS
# ============================================


class CategoryBase(BaseModel):
    """Base category schema with common fields"""

    name: str = Field(..., min_length=1, max_length=100)
    color: str = Field(..., max_length=7)
    icon: Optional[str] = Field(None, max_length=50)


# ============================================
# REQUEST SCHEMAS
# ============================================


class CategoryCreate(CategoryBase):
    """
    Schema for creating a custom category
    System categories cannot be created through the API
    """

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Gym Membership",
                    "color": "#FF5733",
                    "icon": "fitness_center",
                },
                {
                    "name": "Pet Care",
                    "color": "#3498DB",
                    "icon": "pets",
                },
            ]
        }
    }

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: str) -> str:
        """Validate hex color format (#RRGGBB)"""
        if not re.match(r"^#[0-9A-Fa-f]{6}$", v):
            raise ValueError("Color must be in hex format (#RRGGBB)")
        return v.upper()

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate and clean category name"""
        v = v.strip()
        if not v:
            raise ValueError("Category name cannot be empty")
        if len(v) > 100:
            raise ValueError("Category name too long")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "name": "My Custom Category",
                "color": "#FF5733",
                "icon": "custom_icon",
            }
        }


class CategoryUpdate(BaseModel):
    """
    Schema for updating a category
    All fields are optional (partial update)
    Only custom categories can be updated
    """

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    color: Optional[str] = Field(None, max_length=7)
    icon: Optional[str] = Field(None, max_length=50)

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Fitness & Sports",
                    "color": "#27AE60",
                },
                {
                    "color": "#E74C3C",
                    "icon": "restaurant",
                },
            ]
        }
    }

    @field_validator("color")
    @classmethod
    def validate_color(cls, v: Optional[str]) -> Optional[str]:
        """Validate hex color format"""
        if v is not None:
            if not re.match(r"^#[0-9A-Fa-f]{6}$", v):
                raise ValueError("Color must be in hex format (#RRGGBB)")
            return v.upper()
        return v

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        """Validate and clean category name"""
        if v is not None:
            v = v.strip()
            if not v:
                raise ValueError("Category name cannot be empty")
            if len(v) > 100:
                raise ValueError("Category name too long")
            return v
        return v


# ============================================
# RESPONSE SCHEMAS
# ============================================


class CategoryResponse(CategoryBase):
    """
    Schema for category response
    """

    id: int
    user_id: Optional[int] = None
    is_system: bool
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "name": "Food & Dining",
                    "color": "#EF4444",
                    "icon": "restaurant",
                    "user_id": None,
                    "is_system": True,
                    "created_at": "2025-10-08T12:00:00Z",
                    "updated_at": "2025-10-08T12:00:00Z",
                },
                {
                    "id": 42,
                    "name": "Gym Membership",
                    "color": "#FF5733",
                    "icon": "fitness_center",
                    "user_id": 7,
                    "is_system": False,
                    "created_at": "2025-10-09T14:30:00Z",
                    "updated_at": "2025-10-09T14:30:00Z",
                },
            ]
        },
    }

    @property
    def is_user_category(self) -> bool:
        """Check if this is a user category"""
        return not self.is_system and self.user_id is not None


class CategoryWithExpenseCount(CategoryResponse):
    """
    Category response with expense count
    Useful for analytics and UI
    """

    expense_count: int = 0
    total_amount: float = 0.0

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Food & Dining",
                "color": "#EF4444",
                "icon": "restaurant",
                "user_id": None,
                "is_system": True,
                "expense_count": 25,
                "total_amount": 1250.50,
                "created_at": "2025-10-08T12:00:00Z",
                "updated_at": "2025-10-08T12:00:00Z",
            }
        }


class CategoryList(BaseModel):
    """
    Schema for list of categories with pagination info
    """

    categories: list[CategoryResponse]
    total: int
    system_count: int
    user_count: int
    page: int = 1
    page_size: int = 50

    class Config:
        json_schema_extra = {
            "example": {
                "categories": [
                    {
                        "id": 1,
                        "name": "Food & Dining",
                        "color": "#EF4444",
                        "icon": "restaurant",
                        "user_id": None,
                        "is_system": True,
                        "created_at": "2025-10-08T12:00:00Z",
                        "updated_at": "2025-10-08T12:00:00Z",
                    }
                ],
                "total": 15,
                "system_count": 11,
                "user_count": 4,
            }
        }


# ============================================
# FILTER SCHEMAS
# ============================================


class CategoryFilter(BaseModel):
    """
    Schema for filtering categories
    """

    is_system: Optional[bool] = None
    search: Optional[str] = Field(None, max_length=100)

    class Config:
        json_schema_extra = {
            "example": {
                "is_system": False,
                "search": "food",
            }
        }
