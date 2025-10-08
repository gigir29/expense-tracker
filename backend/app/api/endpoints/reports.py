"""
Report endpoints for expense analytics and statistics
"""

from datetime import date, datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import redis_client, make_cache_key
from app.api.dependencies import get_current_verified_user
from app.crud import expense as expense_crud
from app.schemas.report import (
    MonthlyReport,
    DateRangeReport,
    SpendingStats,
)
from app.schemas.expense import (
    ExpenseByCategory,
    ExpenseByPaymentMethod,
    ExpenseSummary,
)
from app.models.user import User


router = APIRouter(prefix="/reports", tags=["Reports"])


# ============================================
# MONTHLY REPORT
# ============================================

@router.get("/monthly", response_model=MonthlyReport)
async def get_monthly_report(
    month: int = Query(..., ge=1, le=12, description="Month (1-12)"),
    year: int = Query(..., ge=2000, le=2100, description="Year"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get comprehensive monthly expense report

    - Total expenses and summary statistics
    - Expenses grouped by category
    - Expenses grouped by payment method
    - Daily breakdown of expenses
    - Cached for 30 minutes per user/month/year
    """
    # Try to get report from cache
    cache_key = make_cache_key("report", "monthly", str(current_user.id), str(year), str(month))
    cached_report = await redis_client.get_json(cache_key)

    if cached_report is not None:
        # Return cached report
        return MonthlyReport(**cached_report)

    # Cache miss - generate report
    # Get expenses for the month
    expenses = await expense_crud.get_by_month(
        db=db, user_id=current_user.id, month=month, year=year
    )

    # Calculate date range for the month
    from calendar import monthrange

    _, last_day = monthrange(year, month)
    date_from = date(year, month, 1)
    date_to = date(year, month, last_day)

    # Get summary statistics
    stats = await expense_crud.get_summary_stats(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    # Get expenses by category
    by_category_data = await expense_crud.get_total_by_category(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    # Calculate percentages for categories
    total_amount = stats["total_amount"]
    by_category = [
        ExpenseByCategory(
            category_id=item["category_id"],
            category_name=item["category_name"],
            category_color=item["category_color"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in by_category_data
    ]

    # Get expenses by payment method
    by_payment_data = await expense_crud.get_total_by_payment_method(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    by_payment_method = [
        ExpenseByPaymentMethod(
            payment_method=item["payment_method"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in by_payment_data
    ]

    # Group expenses by day for daily totals
    daily_totals = {}
    for exp in expenses:
        day_key = exp.date.isoformat()
        if day_key not in daily_totals:
            daily_totals[day_key] = 0
        daily_totals[day_key] += float(exp.amount)

    daily_breakdown = [
        {"date": day, "amount": amount}
        for day, amount in sorted(daily_totals.items())
    ]

    # Get top 10 most expensive items
    sorted_expenses = sorted(
        expenses, key=lambda x: x.amount, reverse=True
    )[:10]
    top_expenses = [
        {
            "id": exp.id,
            "amount": float(exp.amount),
            "date": exp.date.isoformat(),
            "category": exp.category.name if exp.category else "Unknown",
            "description": exp.description or "",
            "payment_method": exp.payment_method.value,
        }
        for exp in sorted_expenses
    ]

    report = MonthlyReport(
        month=month,
        year=year,
        summary=ExpenseSummary(
            total_expenses=stats["total_expenses"],
            total_amount=stats["total_amount"],
            average_amount=stats["average_amount"],
            min_amount=stats["min_amount"],
            max_amount=stats["max_amount"],
            period_start=date_from,
            period_end=date_to,
        ),
        by_category=by_category,
        by_payment_method=by_payment_method,
        daily_totals=daily_breakdown,
        top_expenses=top_expenses,
    )

    # Cache the report for 30 minutes
    await redis_client.set_json(cache_key, report.model_dump(mode="json"), expire=1800)

    return report


# ============================================
# DATE RANGE REPORT
# ============================================

@router.get("/date-range", response_model=DateRangeReport)
async def get_date_range_report(
    date_from: date = Query(..., description="Start date"),
    date_to: date = Query(..., description="End date"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get expense report for a custom date range

    - Similar to monthly report but for any date range
    - Includes daily and weekly breakdowns
    """
    # Validate date range
    if date_from > date_to:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="date_from must be before or equal to date_to",
        )

    # Get expenses for date range
    expenses = await expense_crud.get_by_date_range(
        db=db,
        user_id=current_user.id,
        date_from=date_from,
        date_to=date_to,
        skip=0,
        limit=10000,  # Get all expenses for the range
    )

    # Get summary statistics
    stats = await expense_crud.get_summary_stats(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    # Get expenses by category
    by_category_data = await expense_crud.get_total_by_category(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    total_amount = stats["total_amount"]
    by_category = [
        ExpenseByCategory(
            category_id=item["category_id"],
            category_name=item["category_name"],
            category_color=item["category_color"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in by_category_data
    ]

    # Get expenses by payment method
    by_payment_data = await expense_crud.get_total_by_payment_method(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    by_payment_method = [
        ExpenseByPaymentMethod(
            payment_method=item["payment_method"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in by_payment_data
    ]

    # Group expenses by day
    daily_totals = {}
    for exp in expenses:
        day_key = exp.date.isoformat()
        if day_key not in daily_totals:
            daily_totals[day_key] = 0
        daily_totals[day_key] += float(exp.amount)

    daily_breakdown = [
        {"date": day, "amount": amount}
        for day, amount in sorted(daily_totals.items())
    ]

    # Group expenses by week (if span > 7 days)
    weekly_breakdown = []
    days_diff = (date_to - date_from).days
    if days_diff > 7:
        from datetime import timedelta

        current_date = date_from
        while current_date <= date_to:
            week_start = current_date
            week_end = min(current_date + timedelta(days=6), date_to)

            week_expenses = [
                exp
                for exp in expenses
                if week_start <= exp.date <= week_end
            ]
            week_total = sum(float(exp.amount) for exp in week_expenses)

            weekly_breakdown.append(
                {
                    "week_start": week_start.isoformat(),
                    "week_end": week_end.isoformat(),
                    "amount": week_total,
                    "expense_count": len(week_expenses),
                }
            )

            current_date += timedelta(days=7)

    return DateRangeReport(
        date_from=date_from,
        date_to=date_to,
        summary=ExpenseSummary(
            total_expenses=stats["total_expenses"],
            total_amount=stats["total_amount"],
            average_amount=stats["average_amount"],
            min_amount=stats["min_amount"],
            max_amount=stats["max_amount"],
            period_start=date_from,
            period_end=date_to,
        ),
        by_category=by_category,
        by_payment_method=by_payment_method,
        daily_breakdown=daily_breakdown,
        weekly_breakdown=weekly_breakdown,
    )


# ============================================
# SPENDING STATISTICS
# ============================================

@router.get("/statistics", response_model=SpendingStats)
async def get_spending_statistics(
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get comprehensive spending statistics for user

    - Lifetime totals and averages
    - Most expensive and most used categories
    - Preferred payment method
    - Current month vs last month comparison
    """
    # Get all-time statistics
    all_time_stats = await expense_crud.get_summary_stats(
        db=db, user_id=current_user.id
    )

    # Calculate per-day and per-month averages
    total_expenses = all_time_stats["total_expenses"]
    if total_expenses > 0:
        # Get first and last expense dates
        all_expenses = await expense_crud.get_all(
            db=db, user_id=current_user.id, skip=0, limit=1000000
        )
        if all_expenses:
            dates = [exp.date for exp in all_expenses]
            first_date = min(dates)
            last_date = max(dates)
            days_diff = (last_date - first_date).days + 1
            months_diff = max(days_diff / 30, 1)

            avg_per_day = (
                all_time_stats["total_amount"] / days_diff
                if days_diff > 0
                else 0
            )
            avg_per_month = all_time_stats["total_amount"] / months_diff
        else:
            avg_per_day = 0
            avg_per_month = 0
    else:
        avg_per_day = 0
        avg_per_month = 0

    # Get category statistics
    category_data = await expense_crud.get_total_by_category(
        db=db, user_id=current_user.id
    )

    most_expensive_category = (
        {
            "name": category_data[0]["category_name"],
            "total": category_data[0]["total_amount"],
        }
        if category_data
        else {"name": "N/A", "total": 0}
    )

    most_used_category = (
        max(category_data, key=lambda x: x["expense_count"])
        if category_data
        else None
    )
    most_used_category_dict = (
        {
            "name": most_used_category["category_name"],
            "count": most_used_category["expense_count"],
        }
        if most_used_category
        else {"name": "N/A", "count": 0}
    )

    # Get payment method statistics
    payment_data = await expense_crud.get_total_by_payment_method(
        db=db, user_id=current_user.id
    )

    preferred_payment_method = (
        max(payment_data, key=lambda x: x["expense_count"])[
            "payment_method"
        ]
        if payment_data
        else "N/A"
    )

    # Current month vs last month
    now = datetime.now()
    current_month_stats = await expense_crud.get_summary_stats(
        db=db,
        user_id=current_user.id,
        date_from=date(now.year, now.month, 1),
        date_to=now.date(),
    )

    # Last month
    if now.month == 1:
        last_month = 12
        last_year = now.year - 1
    else:
        last_month = now.month - 1
        last_year = now.year

    from calendar import monthrange

    _, last_day = monthrange(last_year, last_month)
    last_month_stats = await expense_crud.get_summary_stats(
        db=db,
        user_id=current_user.id,
        date_from=date(last_year, last_month, 1),
        date_to=date(last_year, last_month, last_day),
    )

    # Calculate month-over-month change
    current_spending = current_month_stats["total_amount"]
    last_spending = last_month_stats["total_amount"]

    if last_spending > 0:
        mom_change = (
            (current_spending - last_spending) / last_spending * 100
        )
    else:
        mom_change = 0.0

    return SpendingStats(
        total_lifetime_spending=all_time_stats["total_amount"],
        total_lifetime_expenses=all_time_stats["total_expenses"],
        average_per_expense=all_time_stats["average_amount"],
        average_per_day=avg_per_day,
        average_per_month=avg_per_month,
        most_expensive_category=most_expensive_category,
        most_used_category=most_used_category_dict,
        preferred_payment_method=preferred_payment_method,
        current_month_spending=current_spending,
        last_month_spending=last_spending,
        month_over_month_change=mom_change,
    )


# ============================================
# BY CATEGORY
# ============================================

@router.get("/by-category", response_model=list[ExpenseByCategory])
async def get_expenses_by_category(
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get expenses grouped by category

    - Returns total amount and count per category
    - Optional date range filter
    """
    # Get data
    category_data = await expense_crud.get_total_by_category(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    # Calculate total for percentages
    total_amount = sum(item["total_amount"] for item in category_data)

    return [
        ExpenseByCategory(
            category_id=item["category_id"],
            category_name=item["category_name"],
            category_color=item["category_color"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in category_data
    ]


# ============================================
# BY PAYMENT METHOD
# ============================================

@router.get("/by-payment-method", response_model=list[ExpenseByPaymentMethod])
async def get_expenses_by_payment_method(
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get expenses grouped by payment method

    - Returns total amount and count per payment method
    - Optional date range filter
    """
    # Get data
    payment_data = await expense_crud.get_total_by_payment_method(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    # Calculate total for percentages
    total_amount = sum(item["total_amount"] for item in payment_data)

    return [
        ExpenseByPaymentMethod(
            payment_method=item["payment_method"],
            total_amount=item["total_amount"],
            expense_count=item["expense_count"],
            percentage=(
                (item["total_amount"] / total_amount * 100)
                if total_amount > 0
                else 0
            ),
        )
        for item in payment_data
    ]


# ============================================
# HELPER FUNCTIONS
# ============================================


async def invalidate_user_reports_cache(user_id: int):
    """
    Invalidate all cached reports for a specific user

    This should be called when a user creates, updates, or deletes an expense
    to ensure reports are regenerated with the latest data
    """
    pattern = make_cache_key("report", "*", str(user_id), "*")
    await redis_client.delete_pattern(pattern)
