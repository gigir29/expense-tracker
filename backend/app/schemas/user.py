"""
User schemas for request/response validation
"""

import re
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field, field_validator

# ============================================
# BASE SCHEMAS
# ============================================


class UserBase(BaseModel):
    """Base user schema with common fields"""

    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)


# ============================================
# REQUEST SCHEMAS
# ============================================


class UserRegister(UserBase):
    """
    Schema for user registration
    """

    password: str = Field(..., min_length=8, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    currency: str = Field(default="USD", max_length=3)
    timezone: str = Field(default="UTC", max_length=50)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """
        Validate password strength:
        - At least 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        - At least one special character
        """
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")

        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")

        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")

        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")

        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")

        return v

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number format (basic validation)"""
        if v is not None and v.strip():
            # Remove spaces and common separators
            cleaned = re.sub(r"[\s\-\(\)]", "", v)
            if not re.match(r"^\+?[0-9]{10,15}$", cleaned):
                raise ValueError("Invalid phone number format")
            return v
        return v

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: str) -> str:
        """Validate currency code (ISO 4217)"""
        if len(v) != 3 or not v.isalpha():
            raise ValueError("Currency must be a 3-letter ISO 4217 code")
        return v.upper()

    class Config:
        json_schema_extra = {
            "example": {
                "email": "user@example.com",
                "password": "SecurePass123!",
                "full_name": "John Doe",
                "phone": "+1234567890",
                "currency": "USD",
                "timezone": "America/New_York",
            }
        }


class UserLogin(BaseModel):
    """
    Schema for user login
    """

    email: EmailStr
    password: str

    class Config:
        json_schema_extra = {
            "example": {"email": "user@example.com", "password": "SecurePass123!"}
        }


class UserUpdate(BaseModel):
    """
    Schema for updating user profile
    All fields are optional (partial update)
    """

    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    currency: Optional[str] = Field(None, max_length=3)
    timezone: Optional[str] = Field(None, max_length=50)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Validate phone number format"""
        if v is not None and v.strip():
            cleaned = re.sub(r"[\s\-\(\)]", "", v)
            if not re.match(r"^\+?[0-9]{10,15}$", cleaned):
                raise ValueError("Invalid phone number format")
            return v
        return v

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, v: Optional[str]) -> Optional[str]:
        """Validate currency code"""
        if v is not None:
            if len(v) != 3 or not v.isalpha():
                raise ValueError("Currency must be a 3-letter ISO 4217 code")
            return v.upper()
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "John Doe Updated",
                "phone": "+1234567890",
                "currency": "EUR",
                "timezone": "Europe/London",
            }
        }


class PasswordChange(BaseModel):
    """
    Schema for changing password (authenticated user)
    """

    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate new password strength"""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v


class PasswordResetRequest(BaseModel):
    """
    Schema for requesting password reset
    """

    email: EmailStr

    class Config:
        json_schema_extra = {"example": {"email": "user@example.com"}}


class PasswordReset(BaseModel):
    """
    Schema for resetting password with token
    """

    token: str
    new_password: str = Field(..., min_length=8, max_length=100)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate new password strength"""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain at least one special character")
        return v


class EmailVerification(BaseModel):
    """
    Schema for email verification
    """

    token: str


# ============================================
# RESPONSE SCHEMAS
# ============================================


class UserResponse(UserBase):
    """
    Schema for user response (without sensitive data)
    """

    id: int
    phone: Optional[str] = None
    currency: str
    timezone: str
    is_verified: bool
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "email": "user@example.com",
                "full_name": "John Doe",
                "phone": "+1234567890",
                "currency": "USD",
                "timezone": "America/New_York",
                "is_verified": True,
                "is_active": True,
                "created_at": "2025-10-08T12:00:00Z",
                "updated_at": "2025-10-08T12:00:00Z",
            }
        }


class UserResponseWithStats(UserResponse):
    """
    User response with additional statistics
    """

    total_expenses: int = 0
    total_amount_spent: float = 0.0
    categories_count: int = 0


# ============================================
# TOKEN SCHEMAS
# ============================================


class Token(BaseModel):
    """
    Schema for JWT token response
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
            }
        }


class TokenWithUser(BaseModel):
    """
    Schema for JWT token response with user data
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "id": 1,
                    "email": "user@example.com",
                    "full_name": "John Doe",
                    "is_verified": True,
                    "is_active": True,
                }
            }
        }


class TokenPayload(BaseModel):
    """
    Schema for JWT token payload
    """

    sub: int  # User ID
    exp: datetime
    type: str  # "access" or "refresh"


class RefreshToken(BaseModel):
    """
    Schema for refresh token request
    """

    refresh_token: str


# ============================================
# MESSAGE SCHEMAS
# ============================================


class Message(BaseModel):
    """
    Generic message response
    """

    message: str

    class Config:
        json_schema_extra = {"example": {"message": "Operation completed successfully"}}


class MessageWithEmail(Message):
    """
    Message response with email
    """

    email: EmailStr

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Verification email sent",
                "email": "user@example.com",
            }
        }
