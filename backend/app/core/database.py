"""
Database configuration and session management
SQLAlchemy 2.0 with async support
"""

import logging
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings

logger = logging.getLogger(__name__)


# ============================================
# DATABASE ENGINE
# ============================================

# Create async engine
engine = create_async_engine(
    settings.get_database_url(),
    echo=settings.DATABASE_ECHO,
    future=True,
    pool_pre_ping=True,  # Verify connections before using them
    # Use NullPool for testing to avoid connection issues
    poolclass=NullPool if settings.is_testing else None,
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# ============================================
# BASE MODEL
# ============================================


class Base(DeclarativeBase):
    """
    Base class for all database models
    """

    pass


# ============================================
# DATABASE SESSION DEPENDENCY
# ============================================


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to get database session

    Usage in FastAPI:
        @app.get("/items")
        async def get_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database session error: {e}")
            raise
        finally:
            await session.close()


# ============================================
# DATABASE UTILITIES
# ============================================


async def init_db() -> None:
    """
    Initialize database - create all tables
    Use only in development or testing
    """
    logger.info("Initializing database...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database initialized successfully")


async def drop_db() -> None:
    """
    Drop all tables - use with caution!
    Only for testing
    """
    if not settings.is_testing:
        raise RuntimeError("drop_db() can only be called in testing environment")

    logger.warning("Dropping all database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    logger.info("✅ Database tables dropped")


async def close_db() -> None:
    """
    Close database connections
    """
    logger.info("Closing database connections...")
    await engine.dispose()
    logger.info("✅ Database connections closed")


async def check_db_connection() -> bool:
    """
    Check if database connection is working
    Returns True if connection is successful, False otherwise
    """
    try:
        async with AsyncSessionLocal() as session:
            # Try to execute a simple query
            from sqlalchemy import text
            await session.execute(text("SELECT 1"))
            logger.info("✅ Database connection successful")
            return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False


# ============================================
# CONTEXT MANAGERS
# ============================================


class DatabaseSession:
    """
    Context manager for database sessions

    Usage:
        async with DatabaseSession() as db:
            result = await db.execute(query)
    """

    def __init__(self):
        self.session: AsyncSession | None = None

    async def __aenter__(self) -> AsyncSession:
        self.session = AsyncSessionLocal()
        return self.session

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            await self.session.rollback()
        else:
            await self.session.commit()
        await self.session.close()


# ============================================
# TESTING UTILITIES
# ============================================


async def get_test_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Get database session for testing
    Creates tables before and drops them after
    """
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Provide session
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    # Drop tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


# ============================================
# LOGGING
# ============================================

if settings.DEBUG:
    logger.info(
        f"Database engine created: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
    logger.info(f"Database echo: {settings.DATABASE_ECHO}")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
