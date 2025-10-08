"""
CRUD operations for EmailVerificationToken model
"""

from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.email_verification_token import EmailVerificationToken


async def get_by_token(
    db: AsyncSession, token: str
) -> Optional[EmailVerificationToken]:
    """
    Get email verification token by token string

    Args:
        db: Database session
        token: Token string

    Returns:
        EmailVerificationToken if found, None otherwise
    """
    result = await db.execute(
        select(EmailVerificationToken).where(
            EmailVerificationToken.token == token
        )
    )
    return result.scalar_one_or_none()


async def get_valid_token(
    db: AsyncSession, token: str
) -> Optional[EmailVerificationToken]:
    """
    Get a valid (not expired, not verified, not revoked)
    email verification token

    Args:
        db: Database session
        token: Token string

    Returns:
        EmailVerificationToken if valid, None otherwise
    """
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.token == token,
                EmailVerificationToken.expires_at > now,
                EmailVerificationToken.verified_at.is_(None),
                EmailVerificationToken.is_revoked.is_(False),
            )
        )
    )
    return result.scalar_one_or_none()


async def get_by_user(
    db: AsyncSession, user_id: int, include_verified: bool = False
) -> list[EmailVerificationToken]:
    """
    Get all email verification tokens for a user

    Args:
        db: Database session
        user_id: User ID
        include_verified: Include verified tokens

    Returns:
        List of email verification tokens
    """
    query = select(EmailVerificationToken).where(
        EmailVerificationToken.user_id == user_id
    )

    if not include_verified:
        query = query.where(EmailVerificationToken.verified_at.is_(None))

    query = query.order_by(EmailVerificationToken.created_at.desc())

    result = await db.execute(query)
    return list(result.scalars().all())


async def create(
    db: AsyncSession,
    user_id: int,
    token: Optional[str] = None,
    expires_at: Optional[datetime] = None,
) -> EmailVerificationToken:
    """
    Create a new email verification token

    Args:
        db: Database session
        user_id: User ID
        token: Optional token string (generated if not provided)
        expires_at: Optional expiration datetime (calculated if not provided)

    Returns:
        Created email verification token
    """
    if token is None:
        token = EmailVerificationToken.generate_token()

    if expires_at is None:
        expires_at = EmailVerificationToken.create_expiration()

    verification_token = EmailVerificationToken(
        user_id=user_id, token=token, expires_at=expires_at
    )

    db.add(verification_token)
    await db.commit()
    await db.refresh(verification_token)

    return verification_token


async def mark_as_verified(
    db: AsyncSession, verification_token: EmailVerificationToken
) -> EmailVerificationToken:
    """
    Mark an email verification token as verified

    Args:
        db: Database session
        verification_token: Email verification token to mark as verified

    Returns:
        Updated email verification token
    """
    verification_token.verified_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(verification_token)

    return verification_token


async def revoke(
    db: AsyncSession, verification_token: EmailVerificationToken
) -> EmailVerificationToken:
    """
    Revoke an email verification token

    Args:
        db: Database session
        verification_token: Email verification token to revoke

    Returns:
        Updated email verification token
    """
    verification_token.is_revoked = True
    await db.commit()
    await db.refresh(verification_token)

    return verification_token


async def revoke_all_for_user(
    db: AsyncSession, user_id: int
) -> int:
    """
    Revoke all active email verification tokens for a user

    Useful when user successfully verifies email or for security reasons

    Args:
        db: Database session
        user_id: User ID

    Returns:
        Number of tokens revoked
    """
    # Get all active tokens
    tokens = await db.execute(
        select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.verified_at.is_(None),
                EmailVerificationToken.is_revoked.is_(False),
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
    db: AsyncSession, verification_token: EmailVerificationToken
) -> None:
    """
    Delete an email verification token (hard delete)

    Args:
        db: Database session
        verification_token: Email verification token to delete
    """
    await db.delete(verification_token)
    await db.commit()


async def delete_expired(db: AsyncSession) -> int:
    """
    Delete all expired email verification tokens

    Useful for cleanup tasks

    Args:
        db: Database session

    Returns:
        Number of tokens deleted
    """
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(EmailVerificationToken).where(
            EmailVerificationToken.expires_at <= now
        )
    )
    tokens = list(result.scalars().all())

    for token in tokens:
        await db.delete(token)

    await db.commit()

    return len(tokens)


async def delete_verified_tokens(db: AsyncSession, days_old: int = 7) -> int:
    """
    Delete verified email verification tokens older than specified days

    Args:
        db: Database session
        days_old: Delete tokens verified more than this many days ago

    Returns:
        Number of tokens deleted
    """
    from datetime import timedelta

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)

    result = await db.execute(
        select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.verified_at.is_not(None),
                EmailVerificationToken.verified_at <= cutoff_date,
            )
        )
    )
    tokens = list(result.scalars().all())

    for token in tokens:
        await db.delete(token)

    await db.commit()

    return len(tokens)


async def has_pending_verification(
    db: AsyncSession, user_id: int
) -> bool:
    """
    Check if user has a pending (valid, not expired) verification token

    Args:
        db: Database session
        user_id: User ID

    Returns:
        True if user has pending verification, False otherwise
    """
    now = datetime.now(timezone.utc)

    result = await db.execute(
        select(EmailVerificationToken).where(
            and_(
                EmailVerificationToken.user_id == user_id,
                EmailVerificationToken.expires_at > now,
                EmailVerificationToken.verified_at.is_(None),
                EmailVerificationToken.is_revoked.is_(False),
            )
        ).limit(1)
    )

    token = result.scalar_one_or_none()
    return token is not None
