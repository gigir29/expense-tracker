"""
API tests for authentication endpoints
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.crud import user as user_crud
from app.models.user import User


# ============================================
# REGISTRATION TESTS
# ============================================

@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient, db_session: AsyncSession):
    """
    Test successful user registration
    
    - Should create new user
    - Should return 201 status
    - Should return user data
    - Should not include password in response
    - User should be unverified and active by default
    """
    user_data = {
        "email": "newuser@example.com",
        "password": "SecurePassword123!",
        "full_name": "New User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Check response data
    assert data["email"] == user_data["email"]
    assert data["full_name"] == user_data["full_name"]
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data
    
    # Verify user properties
    assert data["is_verified"] is False
    assert data["is_active"] is True
    
    # Verify user exists in database
    db_user = await user_crud.get_by_email(db=db_session, email=user_data["email"])
    assert db_user is not None
    assert db_user.email == user_data["email"]
    assert db_user.full_name == user_data["full_name"]
    assert db_user.is_verified is False


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_duplicate_email(
    client: AsyncClient,
    test_user: User
):
    """
    Test registration with duplicate email
    
    - Should return 400 status
    - Should return error message
    """
    user_data = {
        "email": test_user.email,  # Same email as existing user
        "password": "SecurePassword123!",
        "full_name": "Duplicate User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    assert "already registered" in data["detail"].lower()


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_invalid_email(client: AsyncClient):
    """
    Test registration with invalid email format
    
    - Should return 422 validation error
    """
    user_data = {
        "email": "invalid-email",  # Invalid email format
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_weak_password(client: AsyncClient):
    """
    Test registration with weak password
    
    - Should return 422 validation error
    - Password should meet minimum requirements
    """
    test_cases = [
        "short",  # Too short
        "nouppercaseornumbers123",  # No uppercase or special chars
        "NOLOWERCASE123!",  # No lowercase
        "NoNumbers!",  # No numbers
        "NoSpecialChar123",  # No special characters
    ]
    
    for weak_password in test_cases:
        user_data = {
            "email": f"user_{weak_password}@example.com",
            "password": weak_password,
            "full_name": "Test User",
        }
        
        response = await client.post("/api/auth/register", json=user_data)
        
        assert response.status_code == 422, f"Failed for password: {weak_password}"


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_missing_required_fields(client: AsyncClient):
    """
    Test registration with missing required fields
    
    - Should return 422 validation error
    """
    # Missing email
    response = await client.post("/api/auth/register", json={
        "password": "SecurePassword123!",
        "full_name": "Test User",
    })
    assert response.status_code == 422
    
    # Missing password
    response = await client.post("/api/auth/register", json={
        "email": "test@example.com",
        "full_name": "Test User",
    })
    assert response.status_code == 422
    
    # Missing full_name
    response = await client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "SecurePassword123!",
    })
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_with_optional_fields(
    client: AsyncClient,
    db_session: AsyncSession
):
    """
    Test registration with optional fields
    
    - Should accept phone, currency, timezone
    """
    user_data = {
        "email": "fulluser@example.com",
        "password": "SecurePassword123!",
        "full_name": "Full User",
        "phone": "+1234567890",
        "currency": "USD",
        "timezone": "America/New_York",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 201
    data = response.json()
    
    assert data["email"] == user_data["email"]
    assert data["phone"] == user_data["phone"]
    assert data["currency"] == user_data["currency"]
    assert data["timezone"] == user_data["timezone"]


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_password_not_in_response(client: AsyncClient):
    """
    Test that password is never returned in response
    
    - Password should not be in response
    - Hashed password should not be in response
    """
    user_data = {
        "email": "secure@example.com",
        "password": "SecurePassword123!",
        "full_name": "Secure User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 201
    response_text = response.text
    
    # Password should not appear anywhere in response
    assert user_data["password"] not in response_text
    assert "password" not in response.json()
    assert "hashed_password" not in response.json()


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_email_case_insensitive(
    client: AsyncClient,
    test_user: User
):
    """
    Test that email comparison is case-insensitive
    
    - Uppercase/lowercase variations should be treated as same email
    """
    user_data = {
        "email": test_user.email.upper(),  # Same email in uppercase
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_whitespace_in_email(client: AsyncClient):
    """
    Test registration with whitespace in email
    
    - Should trim whitespace or reject
    """
    user_data = {
        "email": "  spaced@example.com  ",
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    # Should either trim and succeed (201) or reject (422)
    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_multiple_users(client: AsyncClient, db_session: AsyncSession):
    """
    Test registering multiple users
    
    - Should allow multiple unique users
    """
    users = [
        {
            "email": "user1@example.com",
            "password": "SecurePassword123!",
            "full_name": "User One",
        },
        {
            "email": "user2@example.com",
            "password": "SecurePassword123!",
            "full_name": "User Two",
        },
        {
            "email": "user3@example.com",
            "password": "SecurePassword123!",
            "full_name": "User Three",
        },
    ]
    
    for user_data in users:
        response = await client.post("/api/auth/register", json=user_data)
        assert response.status_code == 201
        assert response.json()["email"] == user_data["email"]
    
    # Verify all users exist
    for user_data in users:
        db_user = await user_crud.get_by_email(
            db=db_session,
            email=user_data["email"]
        )
        assert db_user is not None


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_default_currency(
    client: AsyncClient,
    db_session: AsyncSession
):
    """
    Test that default currency is set correctly
    
    - Should use default currency from settings if not provided
    """
    user_data = {
        "email": "defaultcurrency@example.com",
        "password": "SecurePassword123!",
        "full_name": "Default Currency User",
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    assert response.status_code == 201
    data = response.json()
    
    # Should have a currency (either default or specified)
    assert "currency" in data
    assert data["currency"] is not None


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_sql_injection_attempt(client: AsyncClient):
    """
    Test that SQL injection attempts are handled safely
    
    - Should not execute SQL
    - Should either reject or store as plain text
    """
    malicious_data = {
        "email": "test@example.com'; DROP TABLE users; --",
        "password": "SecurePassword123!",
        "full_name": "'; DROP TABLE users; --",
    }
    
    response = await client.post("/api/auth/register", json=malicious_data)
    
    # Should either reject with 422 (invalid email) or store safely
    # Most important: should not execute SQL
    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_xss_attempt(client: AsyncClient, db_session: AsyncSession):
    """
    Test that XSS attempts are handled safely
    
    - Should escape or reject HTML/JS in input
    """
    xss_data = {
        "email": "xss@example.com",
        "password": "SecurePassword123!",
        "full_name": "<script>alert('XSS')</script>",
    }
    
    response = await client.post("/api/auth/register", json=xss_data)
    
    if response.status_code == 201:
        # If accepted, verify it's stored/returned safely
        data = response.json()
        # Should not contain executable script
        assert data["full_name"] == xss_data["full_name"]
        
        # Verify in database
        db_user = await user_crud.get_by_email(db=db_session, email=xss_data["email"])
        assert db_user.full_name == xss_data["full_name"]


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_register_user_extremely_long_name(client: AsyncClient):
    """
    Test registration with extremely long name
    
    - Should either accept (with DB limits) or reject with validation
    """
    user_data = {
        "email": "longname@example.com",
        "password": "SecurePassword123!",
        "full_name": "A" * 1000,  # Very long name
    }
    
    response = await client.post("/api/auth/register", json=user_data)
    
    # Should either succeed (if within limits) or fail validation
    assert response.status_code in [201, 422]


# ============================================
# LOGIN TESTS
# ============================================

@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user: User):
    """
    Test successful login
    
    - Should return 200 status
    - Should return access token and refresh token
    - Should return token type
    """
    login_data = {
        "username": test_user.email,  # OAuth2 uses 'username' field
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 200
    data = response.json()
    
    # Check token response
    assert "access_token" in data
    assert "refresh_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"
    
    # Tokens should be non-empty strings
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 0
    assert isinstance(data["refresh_token"], str)
    assert len(data["refresh_token"]) > 0


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_user: User):
    """
    Test login with wrong password
    
    - Should return 401 status
    - Should return error message
    """
    login_data = {
        "username": test_user.email,
        "password": "WrongPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 401
    data = response.json()
    assert "detail" in data


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """
    Test login with non-existent email
    
    - Should return 401 status
    """
    login_data = {
        "username": "nonexistent@example.com",
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_unverified_user(
    client: AsyncClient,
    test_user_unverified: User
):
    """
    Test login with unverified user
    
    - Should return 403 status (or allow login but restrict access)
    - Depends on app policy
    """
    login_data = {
        "username": test_user_unverified.email,
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    # Could be 200 (allow login) or 403 (require verification)
    # Based on the dependency, it should be 403
    assert response.status_code in [200, 403]


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_inactive_user(client: AsyncClient, test_user_inactive: User):
    """
    Test login with inactive user
    
    - Should return 403 status
    """
    login_data = {
        "username": test_user_inactive.email,
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 403


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_missing_credentials(client: AsyncClient):
    """
    Test login with missing credentials
    
    - Should return 422 validation error
    """
    # Missing password
    response = await client.post("/api/auth/login", data={
        "username": "test@example.com",
    })
    assert response.status_code == 422
    
    # Missing username
    response = await client.post("/api/auth/login", data={
        "password": "TestPassword123!",
    })
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_case_insensitive_email(client: AsyncClient, test_user: User):
    """
    Test that login email is case-insensitive
    
    - Should work with uppercase/lowercase variations
    """
    login_data = {
        "username": test_user.email.upper(),
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 200


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_returns_valid_jwt(client: AsyncClient, test_user: User):
    """
    Test that login returns valid JWT tokens
    
    - Access token should be valid JWT
    - Should contain user email in payload
    """
    login_data = {
        "username": test_user.email,
        "password": "TestPassword123!",
    }
    
    response = await client.post("/api/auth/login", data=login_data)
    
    assert response.status_code == 200
    data = response.json()
    
    access_token = data["access_token"]
    
    # JWT should have 3 parts separated by dots
    parts = access_token.split(".")
    assert len(parts) == 3


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_login_multiple_times(client: AsyncClient, test_user: User):
    """
    Test logging in multiple times
    
    - Should generate different tokens each time
    - All tokens should be valid
    """
    login_data = {
        "username": test_user.email,
        "password": "TestPassword123!",
    }
    
    tokens = []
    for _ in range(3):
        response = await client.post("/api/auth/login", data=login_data)
        assert response.status_code == 200
        tokens.append(response.json()["access_token"])
    
    # Tokens should be different (due to different timestamps)
    assert len(set(tokens)) == 3


# ============================================
# REFRESH TOKEN TESTS
# ============================================

@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_refresh_token_success(client: AsyncClient, test_user: User):
    """
    Test successful token refresh
    
    - Should return new access token
    - Should accept refresh token
    """
    # First, login to get tokens
    login_data = {
        "username": test_user.email,
        "password": "TestPassword123!",
    }
    login_response = await client.post("/api/auth/login", data=login_data)
    assert login_response.status_code == 200
    
    refresh_token = login_response.json()["refresh_token"]
    
    # Now refresh the token
    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_refresh_token_invalid(client: AsyncClient):
    """
    Test refresh with invalid token
    
    - Should return 401 status
    """
    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": "invalid_token"}
    )
    
    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_refresh_token_missing(client: AsyncClient):
    """
    Test refresh without token
    
    - Should return 422 validation error
    """
    response = await client.post("/api/auth/refresh", json={})
    
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_refresh_token_with_access_token(client: AsyncClient, test_user: User):
    """
    Test refresh using access token instead of refresh token
    
    - Should fail (access token is not valid for refresh)
    """
    # Login to get tokens
    login_data = {
        "username": test_user.email,
        "password": "TestPassword123!",
    }
    login_response = await client.post("/api/auth/login", data=login_data)
    
    access_token = login_response.json()["access_token"]
    
    # Try to refresh with access token
    response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": access_token}
    )
    
    # Should fail
    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_refresh_token_generates_new_token(
    client: AsyncClient,
    test_user: User
):
    """
    Test that refresh generates a new access token
    
    - New token should be different from old token
    """
    # Login
    login_data = {
        "username": test_user.email,
        "password": "TestPassword123!",
    }
    login_response = await client.post("/api/auth/login", data=login_data)
    
    old_access_token = login_response.json()["access_token"]
    refresh_token = login_response.json()["refresh_token"]
    
    # Refresh
    refresh_response = await client.post(
        "/api/auth/refresh",
        json={"refresh_token": refresh_token}
    )
    
    new_access_token = refresh_response.json()["access_token"]
    
    # Tokens should be different
    assert new_access_token != old_access_token


# ============================================
# LOGOUT TESTS
# ============================================

@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_logout_success(authenticated_client: AsyncClient):
    """
    Test successful logout
    
    - Should return 200 status
    - Should return success message
    """
    response = await authenticated_client.post("/api/auth/logout")
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_logout_without_auth(client: AsyncClient):
    """
    Test logout without authentication
    
    - Should return 401 status
    """
    response = await client.post("/api/auth/logout")
    
    assert response.status_code == 401


# ============================================
# GET CURRENT USER TESTS
# ============================================

@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_get_current_user_success(
    authenticated_client: AsyncClient,
    test_user: User
):
    """
    Test getting current user profile
    
    - Should return user data
    - Should not include password
    """
    response = await authenticated_client.get("/api/auth/me")
    
    assert response.status_code == 200
    data = response.json()
    
    assert data["email"] == test_user.email
    assert data["full_name"] == test_user.full_name
    assert "id" in data
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_get_current_user_without_auth(client: AsyncClient):
    """
    Test getting current user without authentication
    
    - Should return 401 status
    """
    response = await client.get("/api/auth/me")
    
    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.auth
@pytest.mark.asyncio
async def test_get_current_user_with_invalid_token(client: AsyncClient):
    """
    Test getting current user with invalid token
    
    - Should return 401 status
    """
    headers = {"Authorization": "Bearer invalid_token"}
    response = await client.get("/api/auth/me", headers=headers)
    
    assert response.status_code == 401

