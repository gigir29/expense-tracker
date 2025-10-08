"""
Category model
Represents expense categories (both system-wide and user-created)
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Category(Base):
    """
    Category model for organizing expenses

    Categories can be:
    - System categories (is_system=True, user_id=None): Available to all users
    - User categories (is_system=False, user_id=set): Created by specific users

    Attributes:
        id: Primary key
        name: Category name
        user_id: Owner user ID (None for system categories)
        color: Hex color code for UI (e.g., #FF5733)
        icon: Icon name/identifier for UI (e.g., 'food', 'transport')
        is_system: Whether this is a system-wide category
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
    """

    __tablename__ = "categories"

    # Primary Key
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Category Information
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Foreign Key to User (nullable for system categories)
    user_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )

    # Display Properties
    color: Mapped[Optional[str]] = mapped_column(
        String(7), nullable=True, default="#6B7280"  # #RRGGBB format  # Gray color as default
    )
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, default="category")

    # System Flag
    is_system: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now()
    )

    # Relationships (will be uncommented as we create other models)
    # user: Mapped[Optional["User"]] = relationship(
    #     "User",
    #     back_populates="categories"
    # )
    # expenses: Mapped[list["Expense"]] = relationship(
    #     "Expense",
    #     back_populates="category",
    #     cascade="all, delete-orphan"
    # )

    def __repr__(self) -> str:
        """String representation of Category"""
        category_type = "System" if self.is_system else "User"
        return f"<Category(id={self.id}, name={self.name}, type={category_type})>"

    def __str__(self) -> str:
        """Human-readable string representation"""
        return self.name

    @property
    def is_user_category(self) -> bool:
        """Check if this is a user-created category"""
        return not self.is_system and self.user_id is not None

    @property
    def is_system_category(self) -> bool:
        """Check if this is a system category"""
        return self.is_system and self.user_id is None

    def can_be_edited_by(self, user_id: int) -> bool:
        """
        Check if a user can edit this category
        System categories cannot be edited
        User categories can only be edited by their owner
        """
        if self.is_system:
            return False
        return self.user_id == user_id

    def can_be_deleted_by(self, user_id: int) -> bool:
        """
        Check if a user can delete this category
        Same rules as editing
        """
        return self.can_be_edited_by(user_id)

    def to_dict(self) -> dict:
        """
        Convert category to dictionary
        Useful for API responses
        """
        return {
            "id": self.id,
            "name": self.name,
            "user_id": self.user_id,
            "color": self.color,
            "icon": self.icon,
            "is_system": self.is_system,
            "is_user_category": self.is_user_category,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


# System categories that will be seeded
SYSTEM_CATEGORIES = [
    {"name": "Comida y Restaurantes", "color": "#EF4444", "icon": "restaurant"},
    {"name": "Transporte", "color": "#3B82F6", "icon": "directions_car"},
    {"name": "Compras", "color": "#8B5CF6", "icon": "shopping_bag"},
    {"name": "Entretenimiento", "color": "#EC4899", "icon": "movie"},
    {"name": "Facturas y Servicios", "color": "#F59E0B", "icon": "receipt"},
    {"name": "Salud", "color": "#10B981", "icon": "medical_services"},
    {"name": "Educación", "color": "#6366F1", "icon": "school"},
    {"name": "Viajes", "color": "#14B8A6", "icon": "flight"},
    {"name": "Cuidado Personal", "color": "#F97316", "icon": "spa"},
    {"name": "Vivienda", "color": "#84CC16", "icon": "home"},
    {"name": "Otros", "color": "#6B7280", "icon": "more_horiz"},
]
