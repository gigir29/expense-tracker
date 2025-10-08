"""
Email Verification Token model
Handles email verification tokens for new users
"""

from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, DateTime, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
import secrets

from app.core.database import Base


class EmailVerificationToken(Base):
    """
    Email Verification Token model

    Stores tokens for email verification after registration
    Tokens expire after a configurable period (default 24 hours)

    Attributes:
        id: Primary key
        user_id: Foreign key to User
        token: Unique token string
        expires_at: Token expiration timestamp
        verified_at: Timestamp when email was verified (NULL if not verified)
        is_revoked: Whether the token has been manually revoked
        created_at: Timestamp of creation
    """

    __tablename__ = "email_verification_tokens"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign Key
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Token Information
    token: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)

    # Expiration
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    # Verification Tracking
    verified_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    is_revoked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # Relationships (will be uncommented as we create other models)
    # user: Mapped["User"] = relationship("User", back_populates="email_verification_tokens")

    def __repr__(self) -> str:
        """String representation of EmailVerificationToken"""
        return f"<EmailVerificationToken(id={self.id}, user_id={self.user_id}, expires={self.expires_at})>"

    def __str__(self) -> str:
        """Human-readable string representation"""
        return f"Verification token for user {self.user_id}"

    @property
    def is_expired(self) -> bool:
        """Check if token has expired"""
        return datetime.utcnow() > self.expires_at

    @property
    def is_verified(self) -> bool:
        """Check if email has been verified using this token"""
        return self.verified_at is not None

    @property
    def is_valid(self) -> bool:
        """
        Check if token is valid
        Token is valid if:
        - Not expired
        - Not verified yet
        - Not revoked
        """
        return not self.is_expired and not self.is_verified and not self.is_revoked

    @property
    def time_until_expiry(self) -> Optional[timedelta]:
        """
        Get time remaining until expiry
        Returns None if already expired
        """
        if self.is_expired:
            return None
        return self.expires_at - datetime.utcnow()

    def mark_as_verified(self) -> None:
        """
        Mark token as verified
        Sets verified_at to current timestamp
        """
        if self.verified_at is None:
            self.verified_at = datetime.utcnow()

    def revoke(self) -> None:
        """
        Revoke the token
        """
        self.is_revoked = True

    def belongs_to_user(self, user_id: int) -> bool:
        """
        Check if token belongs to a specific user
        """
        return self.user_id == user_id

    def to_dict(self) -> dict:
        """
        Convert token to dictionary
        Note: Only includes non-sensitive information
        """
        return {
            "id": self.id,
            "user_id": self.user_id,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "is_expired": self.is_expired,
            "is_verified": self.is_verified,
            "is_revoked": self.is_revoked,
            "is_valid": self.is_valid,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "verified_at": self.verified_at.isoformat() if self.verified_at else None,
        }

    @staticmethod
    def generate_token() -> str:
        """
        Generate a secure random token

        Returns:
            A URL-safe token string
        """
        return secrets.token_urlsafe(32)

    @staticmethod
    def create_expiration(hours: int = 24) -> datetime:
        """
        Create expiration timestamp

        Args:
            hours: Number of hours until expiration (default 24)

        Returns:
            Expiration datetime
        """
        return datetime.utcnow() + timedelta(hours=hours)

