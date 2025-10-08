"""
Test configuration and fixtures for pytest
"""

import asyncio
import os
from typing import AsyncGenerator, Generator
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)
from sqlalchemy.pool import NullPool

# Set testing environment
os.environ["ENVIRONMENT"] = "testing"
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["TEST_DATABASE_URL"] = "sqlite+aiosqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-testing-only"
os.environ["DEBUG"] = "True"
os.environ["REDIS_ENABLED"] = "False"
os.environ["SMTP_ENABLED"] = "False"

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings
from app.core.security import hash_password, create_access_token
from app.models.user import User
from app.models.category import Category, SYSTEM_CATEGORIES
from app.crud import user as user_crud


# ============================================
# ASYNCIO CONFIGURATION
# ============================================

@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """
    Create an event loop for the entire test session
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ============================================
# DATABASE FIXTURES
# ============================================

# Test database engine
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool,
)

TestSessionLocal = async_sessionmaker(
    test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Create a fresh database for each test
    
    - Creates all tables before test
    - Provides a session
    - Drops all tables after test
    """
    # Create all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Create session
    async with TestSessionLocal() as session:
        yield session

    # Drop all tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def db_with_data(db_session: AsyncSession) -> AsyncSession:
    """
    Database session with initial seed data (system categories)
    """
    # Seed system categories
    for cat_data in SYSTEM_CATEGORIES:
        category = Category(
            name=cat_data["name"],
            color=cat_data["color"],
            icon=cat_data["icon"],
            is_system=True,
        )
        db_session.add(category)
    
    await db_session.commit()
    
    return db_session


# ============================================
# USER FIXTURES
# ============================================

@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession) -> User:
    """
    Create a test user
    
    Email: test@example.com
    Password: TestPassword123!
    Verified: True
    Active: True
    """
    user = User(
        email="test@example.com",
        hashed_password=hash_password("TestPassword123!"),
        full_name="Test User",
        is_verified=True,
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_user_unverified(db_session: AsyncSession) -> User:
    """
    Create an unverified test user
    
    Email: unverified@example.com
    Password: TestPassword123!
    Verified: False
    Active: True
    """
    user = User(
        email="unverified@example.com",
        hashed_password=hash_password("TestPassword123!"),
        full_name="Unverified User",
        is_verified=False,
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def test_user_inactive(db_session: AsyncSession) -> User:
    """
    Create an inactive test user
    
    Email: inactive@example.com
    Password: TestPassword123!
    Verified: True
    Active: False
    """
    user = User(
        email="inactive@example.com",
        hashed_password=hash_password("TestPassword123!"),
        full_name="Inactive User",
        is_verified=True,
        is_active=False,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


@pytest_asyncio.fixture
async def other_user(db_session: AsyncSession) -> User:
    """
    Create another test user (for ownership tests)
    
    Email: other@example.com
    Password: TestPassword123!
    Verified: True
    Active: True
    """
    user = User(
        email="other@example.com",
        hashed_password=hash_password("TestPassword123!"),
        full_name="Other User",
        is_verified=True,
        is_active=True,
    )
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    return user


# ============================================
# AUTHENTICATION FIXTURES
# ============================================

@pytest.fixture
def test_user_token(test_user: User) -> str:
    """
    Generate access token for test user
    """
    return create_access_token(subject=str(test_user.id))


@pytest.fixture
def other_user_token(other_user: User) -> str:
    """
    Generate access token for other user
    """
    return create_access_token(subject=str(other_user.id))


@pytest.fixture
def auth_headers(test_user_token: str) -> dict:
    """
    Generate authorization headers for test user
    """
    return {"Authorization": f"Bearer {test_user_token}"}


@pytest.fixture
def other_auth_headers(other_user_token: str) -> dict:
    """
    Generate authorization headers for other user
    """
    return {"Authorization": f"Bearer {other_user_token}"}


# ============================================
# API CLIENT FIXTURES
# ============================================

@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an async HTTP client for testing API endpoints
    
    - Overrides the database dependency to use test database
    - Provides AsyncClient for making requests
    """
    # Override database dependency
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # Create client with ASGITransport
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    # Clear overrides
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def authenticated_client(
    db_session: AsyncSession,
    test_user: User,
    auth_headers: dict,
) -> AsyncGenerator[AsyncClient, None]:
    """
    Create an authenticated HTTP client
    
    - Uses test_user credentials
    - Includes authorization headers
    """
    # Override database dependency
    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    # Create client with authentication headers
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        headers=auth_headers
    ) as ac:
        yield ac

    # Clear overrides
    app.dependency_overrides.clear()


# ============================================
# CATEGORY FIXTURES
# ============================================

@pytest_asyncio.fixture
async def system_category(db_session: AsyncSession) -> Category:
    """
    Create a system category for testing
    """
    category = Category(
        name="Food & Dining",
        color="#FF6B6B",
        icon="🍔",
        is_system=True,
    )
    db_session.add(category)
    await db_session.commit()
    await db_session.refresh(category)
    return category


@pytest_asyncio.fixture
async def user_category(db_session: AsyncSession, test_user: User) -> Category:
    """
    Create a user-defined category for testing
    """
    category = Category(
        name="My Custom Category",
        user_id=test_user.id,
        color="#4ECDC4",
        icon="💰",
        is_system=False,
    )
    db_session.add(category)
    await db_session.commit()
    await db_session.refresh(category)
    return category


# ============================================
# UTILITY FIXTURES
# ============================================

@pytest.fixture
def sample_user_data() -> dict:
    """
    Sample user registration data
    """
    return {
        "email": "newuser@example.com",
        "password": "SecurePassword123!",
        "full_name": "New User",
    }


@pytest.fixture
def sample_login_data() -> dict:
    """
    Sample login data for test user
    """
    return {
        "username": "test@example.com",  # OAuth2 uses 'username' field
        "password": "TestPassword123!",
    }


@pytest.fixture
def sample_category_data() -> dict:
    """
    Sample category creation data
    """
    return {
        "name": "Test Category",
        "color": "#FF5733",
        "icon": "🎯",
    }


@pytest.fixture
def sample_expense_data(system_category: Category) -> dict:
    """
    Sample expense creation data
    """
    return {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "description": "Test expense",
        "payment_method": "cash",
    }


# ============================================
# CLEANUP
# ============================================

@pytest.fixture(autouse=True)
def cleanup_test_db():
    """
    Cleanup test database file after all tests
    """
    yield
    # This runs after each test
    # The database is already dropped by db_session fixture


def pytest_configure(config):
    """
    Configure pytest with custom settings
    """
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
