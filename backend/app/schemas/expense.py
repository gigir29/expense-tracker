"""
Expense schemas for request/response validation
"""

from datetime import date, datetime
from typing import Optional
from decimal import Decimal
from pydantic import BaseModel, Field, field_validator
from enum import Enum

from app.schemas.category import CategoryResponse


# ============================================
# ENUMS
# ============================================

class PaymentMethodEnum(str, Enum):
    """Payment method enumeration"""

    CASH = "Cash"
    CREDIT_CARD = "Credit Card"
    DEBIT_CARD = "Debit Card"
    BANK_TRANSFER = "Bank Transfer"
    OTHER = "Other"


# ============================================
# BASE SCHEMAS
# ============================================

class ExpenseBase(BaseModel):
    """Base expense schema with common fields"""

    amount: Decimal = Field(..., gt=0, decimal_places=2)
    category_id: int = Field(..., gt=0)
    date: date
    description: Optional[str] = Field(None, max_length=500)
    payment_method: PaymentMethodEnum


# ============================================
# REQUEST SCHEMAS
# ============================================

class ExpenseCreate(ExpenseBase):
    """
    Schema for creating an expense
    """

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        """Validate amount is positive and reasonable"""
        if v <= 0:
            raise ValueError("Amount must be greater than 0")
        if v > Decimal("99999999.99"):
            raise ValueError("Amount is too large")
        # Ensure max 2 decimal places
        if v.as_tuple().exponent < -2:
            raise ValueError("Amount can have maximum 2 decimal places")
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Clean and validate description"""
        if v is not None:
            v = v.strip()
            if not v:
                return None
            if len(v) > 500:
                raise ValueError("Description too long (max 500 characters)")
            return v
        return v

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: date) -> date:
        """Validate date is not in the future"""
        if v > date.today():
            raise ValueError("Expense date cannot be in the future")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "amount": 45.99,
                "category_id": 1,
                "date": "2025-10-08",
                "description": "Lunch at restaurant",
                "payment_method": "Credit Card",
            }
        }


class ExpenseUpdate(BaseModel):
    """
    Schema for updating an expense
    All fields are optional (partial update)
    """

    amount: Optional[Decimal] = Field(None, gt=0, decimal_places=2)
    category_id: Optional[int] = Field(None, gt=0)
    date: Optional[date] = None
    description: Optional[str] = Field(None, max_length=500)
    payment_method: Optional[PaymentMethodEnum] = None

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate amount if provided"""
        if v is not None:
            if v <= 0:
                raise ValueError("Amount must be greater than 0")
            if v > Decimal("99999999.99"):
                raise ValueError("Amount is too large")
            if v.as_tuple().exponent < -2:
                raise ValueError("Amount can have maximum 2 decimal places")
            return v
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: Optional[str]) -> Optional[str]:
        """Clean and validate description"""
        if v is not None:
            v = v.strip()
            if not v:
                return None
            if len(v) > 500:
                raise ValueError("Description too long")
            return v
        return v

    @field_validator("date")
    @classmethod
    def validate_date(cls, v: Optional[date]) -> Optional[date]:
        """Validate date if provided"""
        if v is not None and v > date.today():
            raise ValueError("Expense date cannot be in the future")
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "amount": 50.00,
                "description": "Updated description",
                "payment_method": "Cash",
            }
        }


# ============================================
# RESPONSE SCHEMAS
# ============================================

class ExpenseResponse(ExpenseBase):
    """
    Schema for expense response
    """

    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    @property
    def is_deleted(self) -> bool:
        """Check if expense is deleted"""
        return self.deleted_at is not None

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 1,
                "amount": 45.99,
                "category_id": 1,
                "date": "2025-10-08",
                "description": "Lunch at restaurant",
                "payment_method": "Credit Card",
                "created_at": "2025-10-08T12:00:00Z",
                "updated_at": "2025-10-08T12:00:00Z",
                "deleted_at": None,
            }
        }


class ExpenseWithCategory(ExpenseResponse):
    """
    Expense response with category details
    """

    category: CategoryResponse

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 1,
                "amount": 45.99,
                "category_id": 1,
                "date": "2025-10-08",
                "description": "Lunch at restaurant",
                "payment_method": "Credit Card",
                "category": {
                    "id": 1,
                    "name": "Food & Dining",
                    "color": "#EF4444",
                    "icon": "restaurant",
                    "user_id": None,
                    "is_system": True,
                    "created_at": "2025-10-08T12:00:00Z",
                    "updated_at": "2025-10-08T12:00:00Z",
                },
                "created_at": "2025-10-08T12:00:00Z",
                "updated_at": "2025-10-08T12:00:00Z",
                "deleted_at": None,
            }
        }


class ExpenseList(BaseModel):
    """
    Schema for list of expenses with pagination info
    """

    expenses: list[ExpenseWithCategory]
    total: int
    page: int
    page_size: int
    total_pages: int
    total_amount: float

    class Config:
        json_schema_extra = {
            "example": {
                "expenses": [],
                "total": 100,
                "page": 1,
                "page_size": 50,
                "total_pages": 2,
                "total_amount": 5432.10,
            }
        }


# ============================================
# FILTER SCHEMAS
# ============================================

class ExpenseFilter(BaseModel):
    """
    Schema for filtering expenses
    """

    # Date filters
    date_from: Optional[date] = None
    date_to: Optional[date] = None
    month: Optional[int] = Field(None, ge=1, le=12)
    year: Optional[int] = Field(None, ge=2000, le=2100)

    # Category filter
    category_id: Optional[int] = Field(None, gt=0)
    category_ids: Optional[list[int]] = None

    # Amount filters
    min_amount: Optional[Decimal] = Field(None, ge=0)
    max_amount: Optional[Decimal] = Field(None, ge=0)

    # Payment method filter
    payment_method: Optional[PaymentMethodEnum] = None
    payment_methods: Optional[list[PaymentMethodEnum]] = None

    # Pagination
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=50, ge=1, le=100)

    # Sorting
    sort_by: Optional[str] = Field(
        default="date", pattern="^(date|amount|created_at)$"
    )
    sort_order: Optional[str] = Field(
        default="desc", pattern="^(asc|desc)$"
    )

    # Include deleted
    include_deleted: bool = False

    @field_validator("date_to")
    @classmethod
    def validate_date_range(cls, v: Optional[date], info) -> Optional[date]:
        """Validate date range"""
        if v is not None and "date_from" in info.data:
            date_from = info.data.get("date_from")
            if date_from and v < date_from:
                raise ValueError("date_to must be after date_from")
        return v

    @field_validator("max_amount")
    @classmethod
    def validate_amount_range(
        cls, v: Optional[Decimal], info
    ) -> Optional[Decimal]:
        """Validate amount range"""
        if v is not None and "min_amount" in info.data:
            min_amount = info.data.get("min_amount")
            if min_amount and v < min_amount:
                raise ValueError(
                    "max_amount must be greater than min_amount"
                )
        return v

    class Config:
        json_schema_extra = {
            "example": {
                "date_from": "2025-10-01",
                "date_to": "2025-10-31",
                "category_id": 1,
                "min_amount": 10.00,
                "max_amount": 100.00,
                "payment_method": "Credit Card",
                "page": 1,
                "page_size": 50,
                "sort_by": "date",
                "sort_order": "desc",
            }
        }


# ============================================
# STATISTICS SCHEMAS
# ============================================

class ExpenseSummary(BaseModel):
    """
    Summary statistics for expenses
    """

    total_expenses: int
    total_amount: float
    average_amount: float
    min_amount: float
    max_amount: float
    period_start: Optional[date] = None
    period_end: Optional[date] = None

    class Config:
        json_schema_extra = {
            "example": {
                "total_expenses": 150,
                "total_amount": 5432.50,
                "average_amount": 36.22,
                "min_amount": 5.00,
                "max_amount": 500.00,
                "period_start": "2025-10-01",
                "period_end": "2025-10-31",
            }
        }


class ExpenseByCategory(BaseModel):
    """
    Expense statistics by category
    """

    category_id: int
    category_name: str
    category_color: str
    total_amount: float
    expense_count: int
    percentage: float

    class Config:
        json_schema_extra = {
            "example": {
                "category_id": 1,
                "category_name": "Food & Dining",
                "category_color": "#EF4444",
                "total_amount": 1234.56,
                "expense_count": 45,
                "percentage": 25.5,
            }
        }


class ExpenseByPaymentMethod(BaseModel):
    """
    Expense statistics by payment method
    """

    payment_method: str
    total_amount: float
    expense_count: int
    percentage: float

    class Config:
        json_schema_extra = {
            "example": {
                "payment_method": "Credit Card",
                "total_amount": 2345.67,
                "expense_count": 78,
                "percentage": 45.2,
            }
        }
