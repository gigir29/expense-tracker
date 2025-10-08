"""
Security utilities for password hashing, JWT tokens, and authentication
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Any

from jose import jwt, JWTError
from passlib.context import CryptContext

from app.core.config import settings


# ============================================
# PASSWORD HASHING
# ============================================

# Bcrypt context for password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt

    Args:
        password: Plain text password

    Returns:
        Hashed password

    Note:
        Bcrypt has a maximum password length of 72 bytes.
        We truncate to 72 bytes to avoid errors.
    """
    # Bcrypt limit is 72 bytes, truncate if necessary
    password_bytes = password.encode("utf-8")[:72]
    password_truncated = password_bytes.decode("utf-8", errors="ignore")
    return pwd_context.hash(password_truncated)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash

    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against

    Returns:
        True if password matches, False otherwise

    Note:
        Bcrypt has a maximum password length of 72 bytes.
        We truncate to 72 bytes to match hash_password behavior.
    """
    # Bcrypt limit is 72 bytes, truncate if necessary
    password_bytes = plain_password.encode("utf-8")[:72]
    password_truncated = password_bytes.decode("utf-8", errors="ignore")
    return pwd_context.verify(password_truncated, hashed_password)


def needs_rehash(hashed_password: str) -> bool:
    """
    Check if a hashed password needs to be rehashed
    (e.g., if security parameters have changed)

    Args:
        hashed_password: Hashed password to check

    Returns:
        True if password needs rehashing, False otherwise
    """
    return pwd_context.needs_update(hashed_password)


# ============================================
# JWT TOKEN GENERATION
# ============================================

def create_access_token(
    subject: int, expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT access token

    Args:
        subject: User ID (subject of the token)
        expires_delta: Optional custom expiration time

    Returns:
        Encoded JWT token
    """
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
        "iat": now,
    }

    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def create_refresh_token(
    subject: int, expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token

    Args:
        subject: User ID (subject of the token)
        expires_delta: Optional custom expiration time

    Returns:
        Encoded JWT refresh token
    """
    now = datetime.now(timezone.utc)
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )

    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",
        "iat": now,
    }

    encoded_jwt = jwt.encode(
        to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM
    )
    return encoded_jwt


def decode_token(token: str) -> Optional[dict[str, Any]]:
    """
    Decode and validate a JWT token

    Args:
        token: JWT token to decode

    Returns:
        Decoded token payload if valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def verify_token(token: str, token_type: str = "access") -> Optional[int]:
    """
    Verify a JWT token and extract the user ID

    Args:
        token: JWT token to verify
        token_type: Expected token type ("access" or "refresh")

    Returns:
        User ID if token is valid, None otherwise
    """
    payload = decode_token(token)
    if payload is None:
        return None

    # Check token type
    if payload.get("type") != token_type:
        return None

    # Extract user ID
    user_id_str = payload.get("sub")
    if user_id_str is None:
        return None

    try:
        user_id = int(user_id_str)
        return user_id
    except (ValueError, TypeError):
        return None


# ============================================
# SECURE TOKEN GENERATION
# ============================================

def generate_secure_token(length: int = 32) -> str:
    """
    Generate a secure random token for email verification,
    password reset, etc.

    Args:
        length: Length of the token (default: 32 bytes)

    Returns:
        URL-safe random token
    """
    return secrets.token_urlsafe(length)


def generate_verification_code(length: int = 6) -> str:
    """
    Generate a numeric verification code

    Args:
        length: Number of digits (default: 6)

    Returns:
        Numeric verification code
    """
    return "".join([str(secrets.randbelow(10)) for _ in range(length)])


# ============================================
# PASSWORD VALIDATION
# ============================================

def validate_password_strength(password: str) -> tuple[bool, list[str]]:
    """
    Validate password strength and return detailed feedback

    Args:
        password: Password to validate

    Returns:
        Tuple of (is_valid, list of error messages)
    """
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")

    if len(password) > 100:
        errors.append("Password must not exceed 100 characters")

    if not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter")

    if not any(c.islower() for c in password):
        errors.append("Password must contain at least one lowercase letter")

    if not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit")

    special_chars = "!@#$%^&*(),.?\":{}|<>"
    if not any(c in special_chars for c in password):
        errors.append("Password must contain at least one special character")

    # Check for common weak passwords
    common_passwords = [
        "password",
        "12345678",
        "qwerty123",
        "abc123",
        "password123",
    ]
    if password.lower() in common_passwords:
        errors.append("Password is too common")

    return len(errors) == 0, errors


# ============================================
# TIMING-SAFE COMPARISON
# ============================================

def constant_time_compare(val1: str, val2: str) -> bool:
    """
    Perform timing-safe string comparison to prevent timing attacks

    Args:
        val1: First string
        val2: Second string

    Returns:
        True if strings are equal, False otherwise
    """
    return secrets.compare_digest(val1, val2)


# ============================================
# TOKEN EXPIRATION
# ============================================

def is_token_expired(expiration_time: datetime) -> bool:
    """
    Check if a token has expired

    Args:
        expiration_time: Token expiration datetime

    Returns:
        True if expired, False otherwise
    """
    return datetime.now(timezone.utc) >= expiration_time


def get_token_expiration(minutes: Optional[int] = None) -> datetime:
    """
    Get token expiration datetime

    Args:
        minutes: Minutes until expiration (default: from settings)

    Returns:
        Expiration datetime
    """
    if minutes is None:
        minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    return datetime.now(timezone.utc) + timedelta(minutes=minutes)


# ============================================
# API KEY GENERATION (for future use)
# ============================================

def generate_api_key() -> str:
    """
    Generate a secure API key

    Returns:
        Secure API key
    """
    return f"et_{secrets.token_urlsafe(32)}"  # et = expense tracker


# ============================================
# RATE LIMITING HELPERS
# ============================================

def get_rate_limit_key(identifier: str, endpoint: str) -> str:
    """
    Generate a rate limit key for Redis

    Args:
        identifier: User ID, IP address, etc.
        endpoint: API endpoint

    Returns:
        Rate limit key
    """
    return f"rate_limit:{endpoint}:{identifier}"
