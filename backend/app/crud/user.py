"""
CRUD operations for User model
"""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.core.security import hash_password, verify_password


async def get_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    """
    Get user by ID

    Args:
        db: Database session
        user_id: User ID

    Returns:
        User if found, None otherwise
    """
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
    """
    Get user by email

    Args:
        db: Database session
        email: User email

    Returns:
        User if found, None otherwise
    """
    result = await db.execute(
        select(User).where(User.email == email.lower())
    )
    return result.scalar_one_or_none()


async def create(
    db: AsyncSession,
    email: str,
    password: str,
    full_name: str,
    **kwargs,
) -> User:
    """
    Create a new user

    Args:
        db: Database session
        email: User email
        password: Plain text password
        full_name: User full name
        **kwargs: Additional user fields

    Returns:
        Created user
    """
    hashed_password = hash_password(password)

    user = User(
        email=email.lower(),
        hashed_password=hashed_password,
        full_name=full_name,
        **kwargs,
    )

    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


async def update(
    db: AsyncSession, user: User, **kwargs
) -> User:
    """
    Update user fields

    Args:
        db: Database session
        user: User to update
        **kwargs: Fields to update

    Returns:
        Updated user
    """
    for key, value in kwargs.items():
        if hasattr(user, key):
            setattr(user, key, value)

    await db.commit()
    await db.refresh(user)

    return user


async def update_password(
    db: AsyncSession, user: User, new_password: str
) -> User:
    """
    Update user password

    Args:
        db: Database session
        user: User to update
        new_password: New plain text password

    Returns:
        Updated user
    """
    user.hashed_password = hash_password(new_password)
    await db.commit()
    await db.refresh(user)

    return user


async def authenticate(
    db: AsyncSession, email: str, password: str
) -> Optional[User]:
    """
    Authenticate user with email and password

    Args:
        db: Database session
        email: User email
        password: Plain text password

    Returns:
        User if authentication successful, None otherwise
    """
    user = await get_by_email(db, email)

    if user is None:
        return None

    if not verify_password(password, user.hashed_password):
        return None

    return user


async def verify_email(db: AsyncSession, user: User) -> User:
    """
    Mark user email as verified

    Args:
        db: Database session
        user: User to verify

    Returns:
        Updated user
    """
    user.is_verified = True
    await db.commit()
    await db.refresh(user)

    return user


async def deactivate(db: AsyncSession, user: User) -> User:
    """
    Deactivate user account

    Args:
        db: Database session
        user: User to deactivate

    Returns:
        Updated user
    """
    user.is_active = False
    await db.commit()
    await db.refresh(user)

    return user


async def activate(db: AsyncSession, user: User) -> User:
    """
    Activate user account

    Args:
        db: Database session
        user: User to activate

    Returns:
        Updated user
    """
    user.is_active = True
    await db.commit()
    await db.refresh(user)

    return user


async def delete(db: AsyncSession, user: User) -> None:
    """
    Delete user (hard delete)

    Args:
        db: Database session
        user: User to delete
    """
    await db.delete(user)
    await db.commit()
