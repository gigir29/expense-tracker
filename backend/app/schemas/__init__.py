"""Pydantic schemas for request/response validation"""

from app.schemas.category import (
    CategoryBase,
    CategoryCreate,
    CategoryFilter,
    CategoryList,
    CategoryResponse,
    CategoryUpdate,
    CategoryWithExpenseCount,
)
from app.schemas.common import (
    COMMON_RESPONSES,
    ErrorResponse,
    MessageResponse,
    ValidationErrorResponse,
)
from app.schemas.expense import (
    ExpenseBase,
    ExpenseByCategory,
    ExpenseByPaymentMethod,
    ExpenseCreate,
    ExpenseFilter,
    ExpenseList,
    ExpenseResponse,
    ExpenseSummary,
    ExpenseUpdate,
    ExpenseWithCategory,
    PaymentMethodEnum,
)
from app.schemas.report import (
    BudgetInsight,
    CategoryTrend,
    CompareMonthsReport,
    CompareMonthsRequest,
    DateRangeReport,
    MonthComparison,
    MonthlyReport,
    MonthlyReportRequest,
    ReportDateRange,
    SpendingStats,
    TopExpenses,
    YearlyReport,
)
from app.schemas.user import (
    EmailVerification,
    Message,
    MessageWithEmail,
    PasswordChange,
    PasswordReset,
    PasswordResetRequest,
    RefreshToken,
    Token,
    TokenPayload,
    UserBase,
    UserLogin,
    UserRegister,
    UserResponse,
    UserResponseWithStats,
    UserUpdate,
)

__all__ = [
    # Common schemas
    "ErrorResponse",
    "ValidationErrorResponse",
    "MessageResponse",
    "COMMON_RESPONSES",
    # User schemas
    "UserBase",
    "UserRegister",
    "UserLogin",
    "UserUpdate",
    "UserResponse",
    "UserResponseWithStats",
    # Password schemas
    "PasswordChange",
    "PasswordResetRequest",
    "PasswordReset",
    # Email schemas
    "EmailVerification",
    # Token schemas
    "Token",
    "TokenPayload",
    "RefreshToken",
    # Message schemas
    "Message",
    "MessageWithEmail",
    # Category schemas
    "CategoryBase",
    "CategoryCreate",
    "CategoryUpdate",
    "CategoryResponse",
    "CategoryWithExpenseCount",
    "CategoryList",
    "CategoryFilter",
    # Expense schemas
    "PaymentMethodEnum",
    "ExpenseBase",
    "ExpenseCreate",
    "ExpenseUpdate",
    "ExpenseResponse",
    "ExpenseWithCategory",
    "ExpenseList",
    "ExpenseFilter",
    "ExpenseSummary",
    "ExpenseByCategory",
    "ExpenseByPaymentMethod",
    # Report schemas
    "ReportDateRange",
    "MonthlyReportRequest",
    "CompareMonthsRequest",
    "MonthlyReport",
    "CategoryTrend",
    "MonthComparison",
    "CompareMonthsReport",
    "DateRangeReport",
    "YearlyReport",
    "SpendingStats",
    "BudgetInsight",
    "TopExpenses",
]
