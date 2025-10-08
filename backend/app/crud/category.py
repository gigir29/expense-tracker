"""
CRUD operations for Category model
"""

from typing import Optional
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.category import Category


async def get_by_id(
    db: AsyncSession, category_id: int, user_id: Optional[int] = None
) -> Optional[Category]:
    """
    Get category by ID

    Args:
        db: Database session
        category_id: Category ID
        user_id: User ID (if provided, will check ownership)

    Returns:
        Category if found, None otherwise
    """
    query = select(Category).where(Category.id == category_id)

    if user_id is not None:
        # User can access system categories or their own categories
        query = query.where(
            or_(Category.user_id == user_id, Category.user_id.is_(None))
        )

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_by_name(
    db: AsyncSession, name: str, user_id: Optional[int] = None
) -> Optional[Category]:
    """
    Get category by name

    Args:
        db: Database session
        name: Category name
        user_id: User ID (for user categories)

    Returns:
        Category if found, None otherwise
    """
    query = select(Category).where(Category.name == name)

    if user_id is not None:
        query = query.where(Category.user_id == user_id)
    else:
        # System category
        query = query.where(Category.user_id.is_(None))

    result = await db.execute(query)
    return result.scalar_one_or_none()


async def get_all(
    db: AsyncSession,
    user_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
) -> list[Category]:
    """
    Get all categories

    Args:
        db: Database session
        user_id: User ID (if provided, returns system + user categories)
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of categories
    """
    query = select(Category).order_by(Category.name)

    if user_id is not None:
        # Return system categories + user's own categories
        query = query.where(
            or_(Category.user_id == user_id, Category.user_id.is_(None))
        )

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().all())


async def get_system_categories(db: AsyncSession) -> list[Category]:
    """
    Get all system categories

    Args:
        db: Database session

    Returns:
        List of system categories
    """
    result = await db.execute(
        select(Category)
        .where(Category.user_id.is_(None))
        .order_by(Category.name)
    )
    return list(result.scalars().all())


async def get_user_categories(
    db: AsyncSession, user_id: int
) -> list[Category]:
    """
    Get all user-created categories

    Args:
        db: Database session
        user_id: User ID

    Returns:
        List of user categories
    """
    result = await db.execute(
        select(Category)
        .where(Category.user_id == user_id)
        .order_by(Category.name)
    )
    return list(result.scalars().all())


async def create(
    db: AsyncSession,
    name: str,
    user_id: Optional[int] = None,
    color: Optional[str] = None,
    icon: Optional[str] = None,
) -> Category:
    """
    Create a new category

    Args:
        db: Database session
        name: Category name
        user_id: User ID (None for system categories)
        color: Category color (hex)
        icon: Category icon

    Returns:
        Created category
    """
    category = Category(
        name=name, user_id=user_id, color=color, icon=icon
    )

    db.add(category)
    await db.commit()
    await db.refresh(category)

    return category


async def update(
    db: AsyncSession, category: Category, **kwargs
) -> Category:
    """
    Update category fields

    Args:
        db: Database session
        category: Category to update
        **kwargs: Fields to update

    Returns:
        Updated category
    """
    # Only allow updating name, color, and icon
    allowed_fields = ["name", "color", "icon"]

    for key, value in kwargs.items():
        if key in allowed_fields and hasattr(category, key):
            setattr(category, key, value)

    await db.commit()
    await db.refresh(category)

    return category


async def delete(db: AsyncSession, category: Category) -> None:
    """
    Delete category (hard delete)

    Note: This will fail if there are expenses linked to this category
    due to foreign key constraints

    Args:
        db: Database session
        category: Category to delete
    """
    await db.delete(category)
    await db.commit()


async def count_all(
    db: AsyncSession, user_id: Optional[int] = None
) -> int:
    """
    Count all categories

    Args:
        db: Database session
        user_id: User ID (if provided, counts system + user categories)

    Returns:
        Total count
    """
    query = select(func.count(Category.id))

    if user_id is not None:
        query = query.where(
            or_(Category.user_id == user_id, Category.user_id.is_(None))
        )

    result = await db.execute(query)
    return result.scalar() or 0


async def count_user_categories(db: AsyncSession, user_id: int) -> int:
    """
    Count user-created categories

    Args:
        db: Database session
        user_id: User ID

    Returns:
        Count of user categories
    """
    result = await db.execute(
        select(func.count(Category.id)).where(Category.user_id == user_id)
    )
    return result.scalar() or 0


async def exists_by_name(
    db: AsyncSession, name: str, user_id: Optional[int] = None
) -> bool:
    """
    Check if a category with the given name exists

    Args:
        db: Database session
        name: Category name
        user_id: User ID (for user categories)

    Returns:
        True if exists, False otherwise
    """
    query = select(func.count(Category.id)).where(Category.name == name)

    if user_id is not None:
        query = query.where(Category.user_id == user_id)
    else:
        query = query.where(Category.user_id.is_(None))

    result = await db.execute(query)
    count = result.scalar() or 0
    return count > 0


async def get_with_expense_count(
    db: AsyncSession,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
) -> list[dict]:
    """
    Get categories with expense count

    Args:
        db: Database session
        user_id: User ID
        skip: Number of records to skip
        limit: Maximum number of records to return

    Returns:
        List of dictionaries with category and expense_count
    """
    from app.models.expense import Expense

    # Query categories with expense count
    query = (
        select(
            Category,
            func.count(Expense.id).label("expense_count"),
        )
        .outerjoin(
            Expense,
            and_(
                Expense.category_id == Category.id,
                Expense.user_id == user_id,
                Expense.deleted_at.is_(None),  # Only non-deleted expenses
            ),
        )
        .where(
            or_(Category.user_id == user_id, Category.user_id.is_(None))
        )
        .group_by(Category.id)
        .order_by(Category.name)
        .offset(skip)
        .limit(limit)
    )

    result = await db.execute(query)
    rows = result.all()

    return [
        {"category": row[0], "expense_count": row[1]} for row in rows
    ]


async def search_categories(
    db: AsyncSession,
    search_term: str,
    user_id: Optional[int] = None,
    limit: int = 10,
) -> list[Category]:
    """
    Search categories by name

    Args:
        db: Database session
        search_term: Search term
        user_id: User ID (if provided, searches in system + user categories)
        limit: Maximum number of results

    Returns:
        List of matching categories
    """
    query = select(Category).where(
        Category.name.ilike(f"%{search_term}%")
    )

    if user_id is not None:
        query = query.where(
            or_(Category.user_id == user_id, Category.user_id.is_(None))
        )

    query = query.order_by(Category.name).limit(limit)

    result = await db.execute(query)
    return list(result.scalars().all())
