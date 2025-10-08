"""
CRUD operations for PasswordResetToken model
"""

from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.password_reset_token import PasswordResetToken


async def get_by_token(
    db: AsyncSession, token: str
) -> Optional[PasswordResetToken]:
    """
    Get password reset token by token string

    Args:
        db: Database session
        token: Token string

    Returns:
        PasswordResetToken if found, None otherwise
    """
    result = await db.execute(
        select(PasswordResetToken).where(PasswordResetToken.token == token)
    )
    return result.scalar_one_or_none()


async def get_valid_token(
    db: AsyncSession, token: str
) -> Optional[PasswordResetToken]:
    """
    Get a valid (not expired, not used, not revoked) password reset token

    Args:
        db: Database session
        token: Token string

    Returns:
        PasswordResetToken if valid, None otherwise
    """
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(PasswordResetToken).where(
            and_(
                PasswordResetToken.token == token,
                PasswordResetToken.expires_at > now,
                PasswordResetToken.used_at.is_(None),
                PasswordResetToken.is_revoked.is_(False),
            )
        )
    )
    return result.scalar_one_or_none()


async def get_by_user(
    db: AsyncSession, user_id: int, include_used: bool = False
) -> list[PasswordResetToken]:
    """
    Get all password reset tokens for a user

    Args:
        db: Database session
        user_id: User ID
        include_used: Include used tokens

    Returns:
        List of password reset tokens
    """
    query = select(PasswordResetToken).where(
        PasswordResetToken.user_id == user_id
    )

    if not include_used:
        query = query.where(PasswordResetToken.used_at.is_(None))

    query = query.order_by(PasswordResetToken.created_at.desc())

    result = await db.execute(query)
    return list(result.scalars().all())


async def create(
    db: AsyncSession,
    user_id: int,
    token: Optional[str] = None,
    expires_at: Optional[datetime] = None,
) -> PasswordResetToken:
    """
    Create a new password reset token

    Args:
        db: Database session
        user_id: User ID
        token: Optional token string (generated if not provided)
        expires_at: Optional expiration datetime (calculated if not provided)

    Returns:
        Created password reset token
    """
    if token is None:
        token = PasswordResetToken.generate_token()

    if expires_at is None:
        expires_at = PasswordResetToken.create_expiration()

    reset_token = PasswordResetToken(
        user_id=user_id, token=token, expires_at=expires_at
    )

    db.add(reset_token)
    await db.commit()
    await db.refresh(reset_token)

    return reset_token


async def mark_as_used(
    db: AsyncSession, reset_token: PasswordResetToken
) -> PasswordResetToken:
    """
    Mark a password reset token as used

    Args:
        db: Database session
        reset_token: Password reset token to mark as used

    Returns:
        Updated password reset token
    """
    reset_token.used_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(reset_token)

    return reset_token


async def revoke(
    db: AsyncSession, reset_token: PasswordResetToken
) -> PasswordResetToken:
    """
    Revoke a password reset token

    Args:
        db: Database session
        reset_token: Password reset token to revoke

    Returns:
        Updated password reset token
    """
    reset_token.is_revoked = True
    await db.commit()
    await db.refresh(reset_token)

    return reset_token


async def revoke_all_for_user(
    db: AsyncSession, user_id: int
) -> int:
    """
    Revoke all active password reset tokens for a user

    Useful when user successfully resets password or for security reasons

    Args:
        db: Database session
        user_id: User ID

    Returns:
        Number of tokens revoked
    """
    # Get all active tokens
    tokens = await db.execute(
        select(PasswordResetToken).where(
            and_(
                PasswordResetToken.user_id == user_id,
                PasswordResetToken.used_at.is_(None),
                PasswordResetToken.is_revoked.is_(False),
            )
        )
    )
    tokens_list = list(tokens.scalars().all())

    # Revoke each token
    for token in tokens_list:
        token.is_revoked = True

    await db.commit()

    return len(tokens_list)


async def delete(
    db: AsyncSession, reset_token: PasswordResetToken
) -> None:
    """
    Delete a password reset token (hard delete)

    Args:
        db: Database session
        reset_token: Password reset token to delete
    """
    await db.delete(reset_token)
    await db.commit()


async def delete_expired(db: AsyncSession) -> int:
    """
    Delete all expired password reset tokens

    Useful for cleanup tasks

    Args:
        db: Database session

    Returns:
        Number of tokens deleted
    """
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(PasswordResetToken).where(
            PasswordResetToken.expires_at <= now
        )
    )
    tokens = list(result.scalars().all())

    for token in tokens:
        await db.delete(token)

    await db.commit()

    return len(tokens)


async def delete_used_tokens(db: AsyncSession, days_old: int = 7) -> int:
    """
    Delete used password reset tokens older than specified days

    Args:
        db: Database session
        days_old: Delete tokens used more than this many days ago

    Returns:
        Number of tokens deleted
    """
    from datetime import timedelta

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)

    result = await db.execute(
        select(PasswordResetToken).where(
            and_(
                PasswordResetToken.used_at.is_not(None),
                PasswordResetToken.used_at <= cutoff_date,
            )
        )
    )
    tokens = list(result.scalars().all())

    for token in tokens:
        await db.delete(token)

    await db.commit()

    return len(tokens)
