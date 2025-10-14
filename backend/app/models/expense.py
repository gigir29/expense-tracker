"""
Expense model
Represents individual expense records for users
"""

import enum
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import (
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class PaymentMethod(str, enum.Enum):
    """Payment method enumeration"""

    CASH = "Cash"
    CREDIT_CARD = "Credit Card"
    DEBIT_CARD = "Debit Card"
    BANK_TRANSFER = "Bank Transfer"
    OTHER = "Other"


class Expense(Base):
    """
    Expense model for tracking user expenses

    Attributes:
        id: Primary key
        user_id: Foreign key to User
        category_id: Foreign key to Category
        amount: Expense amount (positive decimal)
        date: Date of expense
        description: Optional description
        payment_method: How the expense was paid
        created_at: Timestamp of record creation
        updated_at: Timestamp of last update
        deleted_at: Timestamp of soft deletion (NULL if not deleted)
    """

    __tablename__ = "expenses"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Foreign Keys
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    # Expense Information
    amount: Mapped[Decimal] = mapped_column(
        Numeric(precision=10, scale=2), nullable=False, index=True
    )
    date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    payment_method: Mapped[str] = mapped_column(
        Enum(PaymentMethod, values_callable=lambda x: [e.value for e in x]),
        nullable=False,
        index=True,
    )

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Soft Delete
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None, index=True
    )

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="expenses")
    category: Mapped["Category"] = relationship("Category", back_populates="expenses")

    def __repr__(self) -> str:
        """String representation of Expense"""
        return f"<Expense(id={self.id}, amount={self.amount}, date={self.date}, user_id={self.user_id})>"

    def __str__(self) -> str:
        """Human-readable string representation"""
        return f"{self.amount} on {self.date}"

    @property
    def is_deleted(self) -> bool:
        """Check if expense is soft-deleted"""
        return self.deleted_at is not None

    @property
    def is_active(self) -> bool:
        """Check if expense is active (not deleted)"""
        return self.deleted_at is None

    def soft_delete(self) -> None:
        """
        Soft delete the expense by setting deleted_at timestamp
        """
        if self.deleted_at is None:
            self.deleted_at = datetime.utcnow()

    def restore(self) -> None:
        """
        Restore a soft-deleted expense
        """
        self.deleted_at = None

    def belongs_to_user(self, user_id: int) -> bool:
        """
        Check if expense belongs to a specific user
        """
        return self.user_id == user_id

    def can_be_accessed_by(self, user_id: int) -> bool:
        """
        Check if a user can access this expense
        Users can only access their own expenses
        """
        return self.belongs_to_user(user_id)

    def can_be_modified_by(self, user_id: int) -> bool:
        """
        Check if a user can modify this expense
        Only the owner can modify, and only if not deleted
        """
        return self.belongs_to_user(user_id) and self.is_active

    def to_dict(self, include_relations: bool = False) -> dict:
        """
        Convert expense to dictionary

        Args:
            include_relations: If True, include user and category info (requires loading)

        Returns:
            Dictionary representation of expense
        """
        result = {
            "id": self.id,
            "user_id": self.user_id,
            "category_id": self.category_id,
            "amount": float(self.amount) if self.amount else 0.0,
            "date": self.date.isoformat() if self.date else None,
            "description": self.description,
            "payment_method": self.payment_method,
            "is_deleted": self.is_deleted,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
        }

        # Include related objects if requested and loaded
        # if include_relations:
        #     if hasattr(self, 'category') and self.category:
        #         result['category'] = self.category.to_dict()
        #     if hasattr(self, 'user') and self.user:
        #         result['user'] = self.user.to_dict()

        return result

    @staticmethod
    def validate_amount(amount: Decimal | float) -> bool:
        """
        Validate that amount is positive

        Args:
            amount: Amount to validate

        Returns:
            True if valid, False otherwise
        """
        try:
            return Decimal(str(amount)) > 0
        except (ValueError, TypeError):
            return False
