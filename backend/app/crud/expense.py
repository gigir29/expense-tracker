"""
CRUD operations for Expense model with soft delete support
"""

from typing import Optional
from datetime import datetime, date, timezone
from decimal import Decimal
from sqlalchemy import select, func, and_, extract
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.expense import Expense, PaymentMethod
from app.models.category import Category


async def get_by_id(
    db: AsyncSession,
    expense_id: int,
    user_id: int,
    include_deleted: bool = False,
) -> Optional[Expense]:
    """
    Get expense by ID

    Args:
        db: Database session
        expense_id: Expense ID
        user_id: User ID (for ownership verification)
        include_deleted: Include soft-deleted expenses

    Returns:
        Expense if found, None otherwise
    """
    query = select(Expense).where(
        and_(Expense.id == expense_id, Expense.user_id == user_id)
    )

    if not include_deleted:
        query = query.where(Expense.deleted_at.is_(None))

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_with_category(
    db: AsyncSession,
    expense_id: int,
    user_id: int,
    include_deleted: bool = False,
) -> Optional[Expense]:
    """
    Get expense by ID with category loaded

    Args:
        db: Database session
        expense_id: Expense ID
        user_id: User ID
        include_deleted: Include soft-deleted expenses

    Returns:
        Expense with category if found, None otherwise
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(and_(Expense.id == expense_id, Expense.user_id == user_id))
    )

    if not include_deleted:
        query = query.where(Expense.deleted_at.is_(None))

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_all(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
    include_deleted: bool = False,
) -> list[Expense]:
    """
    Get all expenses for a user

    Args:
        db: Database session
        user_id: User ID
        skip: Number of records to skip
        limit: Maximum number of records to return
        include_deleted: Include soft-deleted expenses

    Returns:
        List of expenses
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(Expense.user_id == user_id)
    )

    if not include_deleted:
        query = query.where(Expense.deleted_at.is_(None))

    query = query.order_by(Expense.date.desc()).offset(skip).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().unique().all())


async def create(
    db: AsyncSession,
    user_id: int,
    category_id: int,
    amount: Decimal,
    expense_date: date,
    description: Optional[str] = None,
    payment_method: PaymentMethod = PaymentMethod.CASH,
) -> Expense:
    """
    Create a new expense

    Args:
        db: Database session
        user_id: User ID
        category_id: Category ID
        amount: Expense amount
        expense_date: Date of expense
        description: Optional description
        payment_method: Payment method

    Returns:
        Created expense
    """
    expense = Expense(
        user_id=user_id,
        category_id=category_id,
        amount=amount,
        date=expense_date,
        description=description,
        payment_method=payment_method,
    )

    db.add(expense)
    await db.commit()
    await db.refresh(expense)

    return expense


async def update(
    db: AsyncSession, expense: Expense, **kwargs
) -> Expense:
    """
    Update expense fields

    Args:
        db: Database session
        expense: Expense to update
        **kwargs: Fields to update

    Returns:
        Updated expense
    """
    allowed_fields = [
        "amount",
        "category_id",
        "date",
        "description",
        "payment_method",
    ]

    for key, value in kwargs.items():
        if key in allowed_fields and hasattr(expense, key):
            setattr(expense, key, value)

    await db.commit()
    await db.refresh(expense)

    return expense


async def soft_delete(db: AsyncSession, expense: Expense) -> Expense:
    """
    Soft delete an expense

    Args:
        db: Database session
        expense: Expense to delete

    Returns:
        Soft-deleted expense
    """
    expense.deleted_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(expense)

    return expense


async def restore(db: AsyncSession, expense: Expense) -> Expense:
    """
    Restore a soft-deleted expense

    Args:
        db: Database session
        expense: Expense to restore

    Returns:
        Restored expense
    """
    expense.deleted_at = None
    await db.commit()
    await db.refresh(expense)

    return expense


async def hard_delete(db: AsyncSession, expense: Expense) -> None:
    """
    Permanently delete an expense

    Args:
        db: Database session
        expense: Expense to delete
    """
    await db.delete(expense)
    await db.commit()


async def count_all(
    db: AsyncSession, user_id: int, include_deleted: bool = False
) -> int:
    """
    Count all expenses for a user

    Args:
        db: Database session
        user_id: User ID
        include_deleted: Include soft-deleted expenses

    Returns:
        Total count
    """
    query = select(func.count(Expense.id)).where(Expense.user_id == user_id)

    if not include_deleted:
        query = query.where(Expense.deleted_at.is_(None))

    result = await db.execute(query)
    return result.scalar() or 0


async def get_by_date_range(
    db: AsyncSession,
    user_id: int,
    date_from: date,
    date_to: date,
    skip: int = 0,
    limit: int = 100,
) -> list[Expense]:
    """
    Get expenses within a date range

    Args:
        db: Database session
        user_id: User ID
        date_from: Start date
        date_to: End date
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of expenses
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(
            and_(
                Expense.user_id == user_id,
                Expense.date >= date_from,
                Expense.date <= date_to,
                Expense.deleted_at.is_(None),
            )
        )
        .order_by(Expense.date.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return list(result.scalars().unique().all())


async def get_by_category(
    db: AsyncSession,
    user_id: int,
    category_id: int,
    skip: int = 0,
    limit: int = 100,
) -> list[Expense]:
    """
    Get expenses by category

    Args:
        db: Database session
        user_id: User ID
        category_id: Category ID
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of expenses
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(
            and_(
                Expense.user_id == user_id,
                Expense.category_id == category_id,
                Expense.deleted_at.is_(None),
            )
        )
        .order_by(Expense.date.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return list(result.scalars().unique().all())


async def get_by_month(
    db: AsyncSession, user_id: int, month: int, year: int
) -> list[Expense]:
    """
    Get expenses for a specific month

    Args:
        db: Database session
        user_id: User ID
        month: Month (1-12)
        year: Year

    Returns:
        List of expenses
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(
            and_(
                Expense.user_id == user_id,
                extract("month", Expense.date) == month,
                extract("year", Expense.date) == year,
                Expense.deleted_at.is_(None),
            )
        )
        .order_by(Expense.date.desc())
    )

    result = await db.execute(query)
    return list(result.scalars().unique().all())


async def get_by_payment_method(
    db: AsyncSession,
    user_id: int,
    payment_method: PaymentMethod,
    skip: int = 0,
    limit: int = 100,
) -> list[Expense]:
    """
    Get expenses by payment method

    Args:
        db: Database session
        user_id: User ID
        payment_method: Payment method
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of expenses
    """
    query = (
        select(Expense)
        .options(joinedload(Expense.category))
        .where(
            and_(
                Expense.user_id == user_id,
                Expense.payment_method == payment_method,
                Expense.deleted_at.is_(None),
            )
        )
        .order_by(Expense.date.desc())
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    return list(result.scalars().unique().all())


async def get_total_by_category(
    db: AsyncSession, user_id: int, date_from: Optional[date] = None,
    date_to: Optional[date] = None
) -> list[dict]:
    """
    Get total expenses grouped by category

    Args:
        db: Database session
        user_id: User ID
        date_from: Optional start date
        date_to: Optional end date

    Returns:
        List of dictionaries with category info and total amount
    """
    query = (
        select(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count"),
        )
        .join(Category, Expense.category_id == Category.id)
        .where(
            and_(Expense.user_id == user_id, Expense.deleted_at.is_(None))
        )
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Expense.amount).desc())
    )

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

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


async def get_total_by_payment_method(
    db: AsyncSession, user_id: int, date_from: Optional[date] = None,
    date_to: Optional[date] = None
) -> list[dict]:
    """
    Get total expenses grouped by payment method

    Args:
        db: Database session
        user_id: User ID
        date_from: Optional start date
        date_to: Optional end date

    Returns:
        List of dictionaries with payment method and total amount
    """
    query = (
        select(
            Expense.payment_method,
            func.sum(Expense.amount).label("total"),
            func.count(Expense.id).label("count"),
        )
        .where(
            and_(Expense.user_id == user_id, Expense.deleted_at.is_(None))
        )
        .group_by(Expense.payment_method)
        .order_by(func.sum(Expense.amount).desc())
    )

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

    result = await db.execute(query)
    rows = result.all()

    return [
        {
            "payment_method": row[0].value,
            "total_amount": float(row[1]) if row[1] else 0.0,
            "expense_count": row[2],
        }
        for row in rows
    ]


async def get_summary_stats(
    db: AsyncSession, user_id: int, date_from: Optional[date] = None,
    date_to: Optional[date] = None
) -> dict:
    """
    Get summary statistics for expenses

    Args:
        db: Database session
        user_id: User ID
        date_from: Optional start date
        date_to: Optional end date

    Returns:
        Dictionary with summary statistics
    """
    query = select(
        func.count(Expense.id),
        func.sum(Expense.amount),
        func.avg(Expense.amount),
        func.min(Expense.amount),
        func.max(Expense.amount),
    ).where(and_(Expense.user_id == user_id, Expense.deleted_at.is_(None)))

    if date_from:
        query = query.where(Expense.date >= date_from)
    if date_to:
        query = query.where(Expense.date <= date_to)

    result = await db.execute(query)
    row = result.one()

    return {
        "total_expenses": row[0] or 0,
        "total_amount": float(row[1]) if row[1] else 0.0,
        "average_amount": float(row[2]) if row[2] else 0.0,
        "min_amount": float(row[3]) if row[3] else 0.0,
        "max_amount": float(row[4]) if row[4] else 0.0,
    }
