"""
Report and statistics schemas for expense analysis
"""

from datetime import date
from typing import Optional
from pydantic import BaseModel, Field, field_validator

from app.schemas.expense import (
    ExpenseByCategory,
    ExpenseByPaymentMethod,
    ExpenseSummary,
)


# ============================================
# REQUEST SCHEMAS
# ============================================

class ReportDateRange(BaseModel):
    """
    Schema for date range selection in reports
    """

    date_from: date
    date_to: date

    @field_validator("date_to")
    @classmethod
    def validate_date_range(cls, v: date, info) -> date:
        """Validate date range"""
        if "date_from" in info.data:
            date_from = info.data.get("date_from")
            if date_from and v < date_from:
                raise ValueError("date_to must be after date_from")
        return v

    class Config:
        json_schema_extra = {
            "example": {"date_from": "2025-10-01", "date_to": "2025-10-31"}
        }


class MonthlyReportRequest(BaseModel):
    """
    Schema for monthly report request
    """

    month: int = Field(..., ge=1, le=12)
    year: int = Field(..., ge=2000, le=2100)

    class Config:
        json_schema_extra = {"example": {"month": 10, "year": 2025}}


class CompareMonthsRequest(BaseModel):
    """
    Schema for comparing multiple months
    """

    months: list[tuple[int, int]] = Field(
        ..., min_length=2, max_length=12
    )  # [(month, year), ...]

    @field_validator("months")
    @classmethod
    def validate_months(
        cls, v: list[tuple[int, int]]
    ) -> list[tuple[int, int]]:
        """Validate month tuples"""
        for month, year in v:
            if not (1 <= month <= 12):
                raise ValueError(f"Invalid month: {month}")
            if not (2000 <= year <= 2100):
                raise ValueError(f"Invalid year: {year}")
        return v

    class Config:
        json_schema_extra = {
            "example": {"months": [[10, 2025], [9, 2025], [8, 2025]]}
        }


# ============================================
# RESPONSE SCHEMAS
# ============================================

class MonthlyReport(BaseModel):
    """
    Complete monthly expense report
    """

    month: int
    year: int
    summary: ExpenseSummary
    by_category: list[ExpenseByCategory]
    by_payment_method: list[ExpenseByPaymentMethod]
    daily_totals: list[dict]  # [{date: str, amount: float}, ...]
    top_expenses: list[dict]  # Top N most expensive items

    class Config:
        json_schema_extra = {
            "example": {
                "month": 10,
                "year": 2025,
                "summary": {
                    "total_expenses": 150,
                    "total_amount": 5432.50,
                    "average_amount": 36.22,
                    "min_amount": 5.00,
                    "max_amount": 500.00,
                    "period_start": "2025-10-01",
                    "period_end": "2025-10-31",
                },
                "by_category": [],
                "by_payment_method": [],
                "daily_totals": [],
                "top_expenses": [],
            }
        }


class CategoryTrend(BaseModel):
    """
    Category spending trend over time
    """

    category_id: int
    category_name: str
    category_color: str
    monthly_data: list[dict]  # [{month: int, year: int, amount: float}, ...]
    total_amount: float
    average_monthly: float
    trend: str  # "increasing", "decreasing", "stable"

    class Config:
        json_schema_extra = {
            "example": {
                "category_id": 1,
                "category_name": "Food & Dining",
                "category_color": "#EF4444",
                "monthly_data": [
                    {"month": 10, "year": 2025, "amount": 1234.56},
                    {"month": 9, "year": 2025, "amount": 1100.00},
                ],
                "total_amount": 2334.56,
                "average_monthly": 1167.28,
                "trend": "increasing",
            }
        }


class MonthComparison(BaseModel):
    """
    Comparison data for a single month
    """

    month: int
    year: int
    total_amount: float
    expense_count: int
    average_amount: float
    by_category: list[ExpenseByCategory]
    change_percentage: Optional[float] = None  # vs previous period

    class Config:
        json_schema_extra = {
            "example": {
                "month": 10,
                "year": 2025,
                "total_amount": 5432.50,
                "expense_count": 150,
                "average_amount": 36.22,
                "by_category": [],
                "change_percentage": 15.5,
            }
        }


class CompareMonthsReport(BaseModel):
    """
    Report comparing multiple months
    """

    months: list[MonthComparison]
    overall_trend: str  # "increasing", "decreasing", "stable"
    highest_spending_month: dict  # {month: int, year: int, amount: float}
    lowest_spending_month: dict
    average_monthly_spending: float

    class Config:
        json_schema_extra = {
            "example": {
                "months": [],
                "overall_trend": "increasing",
                "highest_spending_month": {
                    "month": 10,
                    "year": 2025,
                    "amount": 5432.50,
                },
                "lowest_spending_month": {
                    "month": 8,
                    "year": 2025,
                    "amount": 3200.00,
                },
                "average_monthly_spending": 4316.25,
            }
        }


class DateRangeReport(BaseModel):
    """
    Custom date range expense report
    """

    date_from: date
    date_to: date
    summary: ExpenseSummary
    by_category: list[ExpenseByCategory]
    by_payment_method: list[ExpenseByPaymentMethod]
    daily_breakdown: list[dict]  # Daily totals
    weekly_breakdown: list[dict]  # Weekly totals (if span > 7 days)

    class Config:
        json_schema_extra = {
            "example": {
                "date_from": "2025-10-01",
                "date_to": "2025-10-31",
                "summary": {
                    "total_expenses": 150,
                    "total_amount": 5432.50,
                    "average_amount": 36.22,
                    "min_amount": 5.00,
                    "max_amount": 500.00,
                    "period_start": "2025-10-01",
                    "period_end": "2025-10-31",
                },
                "by_category": [],
                "by_payment_method": [],
                "daily_breakdown": [],
                "weekly_breakdown": [],
            }
        }


class YearlyReport(BaseModel):
    """
    Complete yearly expense report
    """

    year: int
    summary: ExpenseSummary
    monthly_breakdown: list[MonthComparison]
    by_category: list[ExpenseByCategory]
    by_payment_method: list[ExpenseByPaymentMethod]
    category_trends: list[CategoryTrend]
    spending_pattern: dict  # Analysis of spending patterns

    class Config:
        json_schema_extra = {
            "example": {
                "year": 2025,
                "summary": {
                    "total_expenses": 1800,
                    "total_amount": 65000.00,
                    "average_amount": 36.11,
                    "min_amount": 5.00,
                    "max_amount": 1500.00,
                    "period_start": "2025-01-01",
                    "period_end": "2025-12-31",
                },
                "monthly_breakdown": [],
                "by_category": [],
                "by_payment_method": [],
                "category_trends": [],
                "spending_pattern": {
                    "highest_spending_day": "Friday",
                    "most_active_category": "Food & Dining",
                    "preferred_payment_method": "Credit Card",
                },
            }
        }


# ============================================
# STATISTICS SCHEMAS
# ============================================

class SpendingStats(BaseModel):
    """
    Comprehensive spending statistics
    """

    total_lifetime_spending: float
    total_lifetime_expenses: int
    average_per_expense: float
    average_per_day: float
    average_per_month: float
    most_expensive_category: dict
    most_used_category: dict
    preferred_payment_method: str
    current_month_spending: float
    last_month_spending: float
    month_over_month_change: float

    class Config:
        json_schema_extra = {
            "example": {
                "total_lifetime_spending": 125000.00,
                "total_lifetime_expenses": 3500,
                "average_per_expense": 35.71,
                "average_per_day": 342.47,
                "average_per_month": 10416.67,
                "most_expensive_category": {
                    "name": "Housing",
                    "total": 45000.00,
                },
                "most_used_category": {
                    "name": "Food & Dining",
                    "count": 1200,
                },
                "preferred_payment_method": "Credit Card",
                "current_month_spending": 5432.50,
                "last_month_spending": 4800.00,
                "month_over_month_change": 13.18,
            }
        }


class BudgetInsight(BaseModel):
    """
    Budget insights and recommendations
    """

    average_monthly_spending: float
    recommended_budget: float
    spending_by_category_percentage: list[ExpenseByCategory]
    suggestions: list[str]  # Spending recommendations

    class Config:
        json_schema_extra = {
            "example": {
                "average_monthly_spending": 5200.00,
                "recommended_budget": 6000.00,
                "spending_by_category_percentage": [],
                "suggestions": [
                    "You're spending 35% on dining out, consider reducing it",
                    "Great job staying under budget!",
                ],
            }
        }


class TopExpenses(BaseModel):
    """
    Top N most expensive items
    """

    period_start: date
    period_end: date
    expenses: list[dict]  # Simplified expense data

    class Config:
        json_schema_extra = {
            "example": {
                "period_start": "2025-10-01",
                "period_end": "2025-10-31",
                "expenses": [
                    {
                        "id": 1,
                        "amount": 500.00,
                        "date": "2025-10-15",
                        "category": "Housing",
                        "description": "Rent payment",
                    }
                ],
            }
        }
