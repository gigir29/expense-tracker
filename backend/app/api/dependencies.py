"""
API dependencies for authentication, authorization, and common utilities
"""

from typing import Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import verify_token
from app.models.user import User
from app.crud import user as user_crud


# ============================================
# SECURITY SCHEMES
# ============================================

# Bearer token security scheme
bearer_scheme = HTTPBearer(
    scheme_name="Bearer",
    description="JWT Bearer Token",
    auto_error=False,
)


# ============================================
# AUTHENTICATION DEPENDENCIES
# ============================================

async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get the current authenticated user from JWT token

    Args:
        credentials: Bearer token credentials
        db: Database session

    Returns:
        Current authenticated user

    Raises:
        HTTPException: If authentication fails
    """
    # Check if credentials are provided
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extract and verify token
    token = credentials.credentials
    user_id = verify_token(token, token_type="access")

    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user = await user_crud.get_by_id(db, user_id)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    return user


async def get_current_verified_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """
    Get the current authenticated user, ensuring email is verified

    Args:
        current_user: Current authenticated user

    Returns:
        Current verified user

    Raises:
        HTTPException: If user email is not verified
    """
    if not current_user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please verify your email.",
        )

    return current_user


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        bearer_scheme
    ),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Get the current authenticated user, or None if not authenticated

    Useful for endpoints that work differently for authenticated users
    but are also accessible to anonymous users

    Args:
        credentials: Bearer token credentials
        db: Database session

    Returns:
        Current user if authenticated, None otherwise
    """
    if credentials is None:
        return None

    token = credentials.credentials
    user_id = verify_token(token, token_type="access")

    if user_id is None:
        return None

    user = await user_crud.get_by_id(db, user_id)

    if user is None or not user.is_active:
        return None

    return user


# ============================================
# RATE LIMITING DEPENDENCY
# ============================================

async def get_client_identifier(request: Request) -> str:
    """
    Get client identifier for rate limiting

    Uses user ID if authenticated, otherwise IP address

    Args:
        request: FastAPI request object

    Returns:
        Client identifier
    """
    # Try to get user from token
    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        user_id = verify_token(token, token_type="access")
        if user_id:
            return f"user:{user_id}"

    # Fall back to IP address
    client_host = request.client.host if request.client else "unknown"
    return f"ip:{client_host}"


# ============================================
# PAGINATION DEPENDENCY
# ============================================

class PaginationParams:
    """
    Common pagination parameters
    """

    def __init__(
        self,
        page: int = 1,
        page_size: int = 50,
    ):
        """
        Initialize pagination parameters

        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
        """
        self.page = max(1, page)
        self.page_size = min(100, max(1, page_size))

    @property
    def skip(self) -> int:
        """Calculate number of items to skip"""
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        """Get page size limit"""
        return self.page_size


# ============================================
# CRUD PERMISSION HELPERS
# ============================================

def verify_resource_ownership(
    resource_user_id: int,
    current_user: User,
    resource_type: str = "resource",
) -> None:
    """
    Verify that the current user owns a resource

    Args:
        resource_user_id: User ID of resource owner
        current_user: Current authenticated user
        resource_type: Type of resource (for error message)

    Raises:
        HTTPException: If user doesn't own the resource
    """
    if resource_user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"You don't have permission to access this {resource_type}",
        )


# ============================================
# VALIDATION HELPERS
# ============================================

def validate_positive_id(resource_id: int, resource_type: str = "ID") -> int:
    """
    Validate that an ID is positive

    Args:
        resource_id: ID to validate
        resource_type: Type of resource (for error message)

    Returns:
        Validated ID

    Raises:
        HTTPException: If ID is invalid
    """
    if resource_id <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid {resource_type}: must be positive",
        )
    return resource_id


# ============================================
# DATABASE TRANSACTION HELPER
# ============================================

async def verify_db_connection(db: AsyncSession = Depends(get_db)) -> None:
    """
    Verify database connection is available

    Useful as a health check dependency

    Args:
        db: Database session

    Raises:
        HTTPException: If database connection fails
    """
    try:
        await db.execute("SELECT 1")
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection error: {str(e)}",
        ) from e
