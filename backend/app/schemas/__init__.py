"""Pydantic schemas for request/response validation"""

from app.schemas.common import (
    ErrorResponse,
    ValidationErrorResponse,
    MessageResponse,
    COMMON_RESPONSES,
)
from app.schemas.user import (
    UserBase,
    UserRegister,
    UserLogin,
    UserUpdate,
    UserResponse,
    UserResponseWithStats,
    PasswordChange,
    PasswordResetRequest,
    PasswordReset,
    EmailVerification,
    Token,
    TokenPayload,
    RefreshToken,
    Message,
    MessageWithEmail,
)
from app.schemas.category import (
    CategoryBase,
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryWithExpenseCount,
    CategoryList,
    CategoryFilter,
)
from app.schemas.expense import (
    PaymentMethodEnum,
    ExpenseBase,
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseResponse,
    ExpenseWithCategory,
    ExpenseList,
    ExpenseFilter,
    ExpenseSummary,
    ExpenseByCategory,
    ExpenseByPaymentMethod,
)
from app.schemas.report import (
    ReportDateRange,
    MonthlyReportRequest,
    CompareMonthsRequest,
    MonthlyReport,
    CategoryTrend,
    MonthComparison,
    CompareMonthsReport,
    DateRangeReport,
    YearlyReport,
    SpendingStats,
    BudgetInsight,
    TopExpenses,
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
