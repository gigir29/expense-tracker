"""
Optimized CRUD operations for reports and analytics
"""

from datetime import date, datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import and_, case, extract, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.category import Category
from app.models.expense import Expense, PaymentMethod


async def get_monthly_trend(
    db: AsyncSession, user_id: int, months: int = 6
) -> List[Dict[str, Any]]:
    """
    Get monthly spending trend for the last N months

    Optimized query using window functions and proper indexing
    """
    # Calculate date range
    end_date = date.today()
    start_date = date(end_date.year, end_date.month, 1)

    # Go back N months
    for _ in range(months - 1):
        if start_date.month == 1:
            start_date = date(start_date.year - 1, 12, 1)
        else:
            start_date = date(start_date.year, start_date.month - 1, 1)

    query = (
        select(
            extract("year", Expense.date).label("year"),
            extract("month", Expense.date).label("month"),
            func.sum(Expense.amount).label("total_amount"),
            func.count(Expense.id).label("total_expenses"),
            func.avg(Expense.amount).label("average_amount"),
        )
        .where(
            and_(
                Expense.user_id == user_id,
                Expense.date >= start_date,
                Expense.date <= end_date,
                Expense.deleted_at.is_(None),
            )
        )
        .group_by(extract("year", Expense.date), extract("month", Expense.date))
        .order_by(
            extract("year", Expense.date).desc(), extract("month", Expense.date).desc()
        )
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "year": int(row[0]),
            "month": int(row[1]),
            "total_amount": float(row[2]) if row[2] else 0.0,
            "total_expenses": row[3],
            "average_amount": float(row[4]) if row[4] else 0.0,
        }
        for row in rows
    ]


async def get_category_breakdown_optimized(
    db: AsyncSession,
    user_id: int,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    limit: int = 10,
) -> List[Dict[str, Any]]:
    """
    Optimized category breakdown with proper joins and limits
    """
    query = (
        select(
            Category.id.label("category_id"),
            Category.name.label("category_name"),
            Category.color.label("category_color"),
            Category.icon.label("category_icon"),
            func.sum(Expense.amount).label("total_amount"),
            func.count(Expense.id).label("expense_count"),
            func.avg(Expense.amount).label("average_amount"),
        )
        .select_from(Expense)
        .join(Category, Expense.category_id == Category.id)
        .where(and_(Expense.user_id == user_id, Expense.deleted_at.is_(None)))
    )

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

    query = (
        query.group_by(Category.id, Category.name, Category.color, Category.icon)
        .order_by(func.sum(Expense.amount).desc())
        .limit(limit)
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "category_id": row[0],
            "category_name": row[1],
            "category_color": row[2],
            "category_icon": row[3],
            "total_amount": float(row[4]) if row[4] else 0.0,
            "expense_count": row[5],
            "average_amount": float(row[6]) if row[6] else 0.0,
        }
        for row in rows
    ]


async def get_payment_method_breakdown_optimized(
    db: AsyncSession,
    user_id: int,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[Dict[str, Any]]:
    """
    Optimized payment method breakdown
    """
    query = select(
        Expense.payment_method,
        func.sum(Expense.amount).label("total_amount"),
        func.count(Expense.id).label("expense_count"),
        func.avg(Expense.amount).label("average_amount"),
    ).where(and_(Expense.user_id == user_id, Expense.deleted_at.is_(None)))

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

    query = query.group_by(Expense.payment_method).order_by(
        func.sum(Expense.amount).desc()
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "payment_method": row[0].value if row[0] else None,
            "total_amount": float(row[1]) if row[1] else 0.0,
            "expense_count": row[2],
            "average_amount": float(row[3]) if row[3] else 0.0,
        }
        for row in rows
    ]


async def get_top_categories_optimized(
    db: AsyncSession,
    user_id: int,
    limit: int = 5,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> List[Dict[str, Any]]:
    """
    Get top spending categories with optimized query
    """
    query = (
        select(
            Category.id.label("category_id"),
            Category.name.label("category_name"),
            Category.color.label("category_color"),
            func.sum(Expense.amount).label("total_amount"),
            func.count(Expense.id).label("expense_count"),
        )
        .select_from(Expense)
        .join(Category, Expense.category_id == Category.id)
        .where(and_(Expense.user_id == user_id, Expense.deleted_at.is_(None)))
    )

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

    query = (
        query.group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Expense.amount).desc())
        .limit(limit)
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "category_id": row[0],
            "category_name": row[1],
            "category_color": row[2],
            "total_amount": float(row[3]) if row[3] else 0.0,
            "expense_count": row[4],
        }
        for row in rows
    ]


async def get_expense_summary_optimized(
    db: AsyncSession,
    user_id: int,
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
) -> Dict[str, Any]:
    """
    Get comprehensive expense summary with single optimized query
    """
    # Base query conditions
    conditions = [Expense.user_id == user_id, Expense.deleted_at.is_(None)]

    if date_from:
        conditions.append(Expense.date >= date_from)
    if date_to:
        conditions.append(Expense.date <= date_to)

    # Single query for all statistics
    query = select(
        func.count(Expense.id).label("total_expenses"),
        func.sum(Expense.amount).label("total_amount"),
        func.avg(Expense.amount).label("average_amount"),
        func.min(Expense.amount).label("min_amount"),
        func.max(Expense.amount).label("max_amount"),
        func.min(Expense.date).label("first_expense_date"),
        func.max(Expense.date).label("last_expense_date"),
    ).where(and_(*conditions))

    result = await db.execute(query)
    row = result.one()

    return {
        "total_expenses": row[0] or 0,
        "total_amount": float(row[1]) if row[1] else 0.0,
        "average_amount": float(row[2]) if row[2] else 0.0,
        "min_amount": float(row[3]) if row[3] else 0.0,
        "max_amount": float(row[4]) if row[4] else 0.0,
        "first_expense_date": row[5],
        "last_expense_date": row[6],
    }


async def get_monthly_comparison_optimized(
    db: AsyncSession,
    user_id: int,
    month1: str,  # Format: "YYYY-MM"
    month2: str,  # Format: "YYYY-MM"
) -> Dict[str, Any]:
    """
    Compare two months with optimized query using CTE
    """
    # Parse month strings
    year1, month1_num = map(int, month1.split("-"))
    year2, month2_num = map(int, month2.split("-"))

    # Create date ranges
    from calendar import monthrange

    _, last_day1 = monthrange(year1, month1_num)
    _, last_day2 = monthrange(year2, month2_num)

    date1_from = date(year1, month1_num, 1)
    date1_to = date(year1, month1_num, last_day1)
    date2_from = date(year2, month2_num, 1)
    date2_to = date(year2, month2_num, last_day2)

    # Use CTE for better performance
    cte_query = text(
        """
        WITH month1_stats AS (
            SELECT 
                COUNT(*) as expense_count,
                COALESCE(SUM(amount), 0) as total_amount,
                COALESCE(AVG(amount), 0) as average_amount
            FROM expenses 
            WHERE user_id = :user_id 
                AND date >= :date1_from 
                AND date <= :date1_to
                AND deleted_at IS NULL
        ),
        month2_stats AS (
            SELECT 
                COUNT(*) as expense_count,
                COALESCE(SUM(amount), 0) as total_amount,
                COALESCE(AVG(amount), 0) as average_amount
            FROM expenses 
            WHERE user_id = :user_id 
                AND date >= :date2_from 
                AND date <= :date2_to
                AND deleted_at IS NULL
        )
        SELECT 
            m1.expense_count as month1_expenses,
            m1.total_amount as month1_total,
            m1.average_amount as month1_average,
            m2.expense_count as month2_expenses,
            m2.total_amount as month2_total,
            m2.average_amount as month2_average
        FROM month1_stats m1, month2_stats m2
    """
    )

    result = await db.execute(
        cte_query,
        {
            "user_id": user_id,
            "date1_from": date1_from,
            "date1_to": date1_to,
            "date2_from": date2_from,
            "date2_to": date2_to,
        },
    )

    row = result.one()

    month1_total = float(row[1]) if row[1] else 0.0
    month2_total = float(row[4]) if row[4] else 0.0

    # Calculate percentage change
    if month2_total > 0:
        percentage_change = ((month1_total - month2_total) / month2_total) * 100
    else:
        percentage_change = 100.0 if month1_total > 0 else 0.0

    return {
        "month1": {
            "month": month1,
            "total_amount": month1_total,
            "total_expenses": row[0] or 0,
            "average_amount": float(row[2]) if row[2] else 0.0,
        },
        "month2": {
            "month": month2,
            "total_amount": month2_total,
            "total_expenses": row[3] or 0,
            "average_amount": float(row[5]) if row[5] else 0.0,
        },
        "comparison": {
            "amount_difference": month1_total - month2_total,
            "percentage_change": percentage_change,
            "expense_difference": (row[0] or 0) - (row[3] or 0),
        },
    }


async def get_recent_expenses_optimized(
    db: AsyncSession, user_id: int, limit: int = 10, offset: int = 0
) -> List[Dict[str, Any]]:
    """
    Get recent expenses with optimized query and proper pagination
    """
    query = (
        select(
            Expense.id,
            Expense.amount,
            Expense.description,
            Expense.date,
            Expense.payment_method,
            Expense.created_at,
            Category.id.label("category_id"),
            Category.name.label("category_name"),
            Category.color.label("category_color"),
            Category.icon.label("category_icon"),
        )
        .select_from(Expense)
        .join(Category, Expense.category_id == Category.id)
        .where(and_(Expense.user_id == user_id, Expense.deleted_at.is_(None)))
        .order_by(Expense.date.desc(), Expense.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "id": row[0],
            "amount": float(row[1]),
            "description": row[2],
            "date": row[3],
            "payment_method": row[4].value if row[4] else None,
            "created_at": row[5],
            "category": {
                "id": row[6],
                "name": row[7],
                "color": row[8],
                "icon": row[9],
            },
        }
        for row in rows
    ]
