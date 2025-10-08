"""
User model
Represents users in the system with authentication and profile information
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    """
    User model for authentication and profile management

    Attributes:
        id: Primary key
        email: Unique email address
        hashed_password: Bcrypt hashed password
        full_name: User's full name
        phone: Optional phone number
        currency: Preferred currency (default: USD)
        timezone: User's timezone (default: UTC)
        is_verified: Email verification status
        is_active: Account active status
        created_at: Timestamp of account creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "users"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Authentication
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Profile Information
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    currency: Mapped[str] = mapped_column(String(3), nullable=False, default="USD")
    timezone: Mapped[str] = mapped_column(String(50), nullable=False, default="UTC")

    # Status Flags
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    # Relationships (will be uncommented as we create other models)
    # expenses: Mapped[list["Expense"]] = relationship(
    #     "Expense",
    #     back_populates="user",
    #     cascade="all, delete-orphan"
    # )
    # categories: Mapped[list["Category"]] = relationship(
    #     "Category",
    #     back_populates="user",
    #     cascade="all, delete-orphan"
    # )
    # email_verification_tokens: Mapped[list["EmailVerificationToken"]] = relationship(
    #     "EmailVerificationToken",
    #     back_populates="user",
    #     cascade="all, delete-orphan"
    # )
    # password_reset_tokens: Mapped[list["PasswordResetToken"]] = relationship(
    #     "PasswordResetToken",
    #     back_populates="user",
    #     cascade="all, delete-orphan"
    # )

    def __repr__(self) -> str:
        """String representation of User"""
        return f"<User(id={self.id}, email={self.email}, name={self.full_name})>"

    def __str__(self) -> str:
        """Human-readable string representation"""
        return f"{self.full_name} ({self.email})"

    @property
    def is_email_verified(self) -> bool:
        """Check if email is verified"""
        return self.is_verified

    @property
    def can_login(self) -> bool:
        """Check if user can login (active and verified)"""
        return self.is_active and self.is_verified

    def to_dict(self) -> dict:
        """
        Convert user to dictionary (excluding sensitive data)
        Useful for API responses
        """
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "phone": self.phone,
            "currency": self.currency,
            "timezone": self.timezone,
            "is_verified": self.is_verified,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
