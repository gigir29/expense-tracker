# Backend Tests

Comprehensive test suite for the Expense Tracker backend API.

## 📋 Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures and configuration
├── test_main.py             # Main app tests
├── unit/                    # Unit tests (fast, isolated)
│   ├── test_models.py
│   ├── test_schemas.py
│   ├── test_security.py
│   └── test_utils.py
├── integration/             # Integration tests (use database)
│   ├── test_auth.py
│   ├── test_categories.py
│   ├── test_expenses.py
│   ├── test_reports.py
│   └── test_exports.py
└── api/                     # API endpoint tests
    ├── test_auth_endpoints.py
    ├── test_category_endpoints.py
    ├── test_expense_endpoints.py
    ├── test_report_endpoints.py
    └── test_export_endpoints.py
```

## 🚀 Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/unit/test_models.py
```

### Run specific test function
```bash
pytest tests/unit/test_models.py::test_user_creation
```

### Run tests by marker
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Authentication tests
pytest -m auth

# Expense tests
pytest -m expense
```

### Run tests in parallel (faster)
```bash
pytest -n auto
```

### Run with verbose output
```bash
pytest -v
```

### Run failed tests only
```bash
pytest --lf
```

### Run specific markers
```bash
pytest -m "unit and not slow"
pytest -m "integration and auth"
```

## 📊 Test Markers

Available markers for categorizing tests:

- `unit` - Unit tests (fast, isolated)
- `integration` - Integration tests (slower, use database)
- `slow` - Slow tests
- `auth` - Authentication tests
- `category` - Category tests
- `expense` - Expense tests
- `report` - Report tests
- `email` - Email tests
- `redis` - Redis/caching tests
- `api` - API endpoint tests
- `crud` - CRUD operation tests
- `model` - Model tests
- `schema` - Schema validation tests
- `security` - Security tests
- `rate_limit` - Rate limiting tests

## 🧪 Test Fixtures

Common fixtures available in `conftest.py`:

### Database Fixtures
- `db_session` - Fresh database session for each test
- `db_with_data` - Database with seed data (system categories)

### User Fixtures
- `test_user` - Verified, active test user
- `test_user_unverified` - Unverified test user
- `test_user_inactive` - Inactive test user
- `other_user` - Another user for ownership tests

### Authentication Fixtures
- `test_user_token` - JWT token for test user
- `other_user_token` - JWT token for other user
- `auth_headers` - Authorization headers for test user
- `other_auth_headers` - Authorization headers for other user

### API Client Fixtures
- `client` - Async HTTP client for API testing
- `authenticated_client` - Pre-authenticated HTTP client

### Category Fixtures
- `system_category` - System category for testing
- `user_category` - User-defined category for testing

### Sample Data Fixtures
- `sample_user_data` - Sample user registration data
- `sample_login_data` - Sample login credentials
- `sample_category_data` - Sample category data
- `sample_expense_data` - Sample expense data

## 📝 Writing Tests

### Example Unit Test
```python
import pytest
from app.core.security import hash_password, verify_password

@pytest.mark.unit
def test_password_hashing():
    """Test password hashing and verification"""
    password = "TestPassword123!"
    hashed = hash_password(password)
    
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("WrongPassword", hashed)
```

### Example Integration Test
```python
import pytest
from app.crud import user as user_crud

@pytest.mark.integration
@pytest.mark.auth
async def test_create_user(db_session):
    """Test user creation in database"""
    user = await user_crud.create(
        db=db_session,
        email="test@example.com",
        password="TestPassword123!",
        full_name="Test User"
    )
    
    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.is_verified is False
    assert user.is_active is True
```

### Example API Test
```python
import pytest

@pytest.mark.api
@pytest.mark.auth
async def test_register_user(client, sample_user_data):
    """Test user registration endpoint"""
    response = await client.post(
        "/api/auth/register",
        json=sample_user_data
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == sample_user_data["email"]
    assert "id" in data
```

### Example Authenticated API Test
```python
import pytest

@pytest.mark.api
@pytest.mark.expense
async def test_create_expense(
    authenticated_client,
    system_category,
    sample_expense_data
):
    """Test expense creation"""
    response = await authenticated_client.post(
        "/api/expenses",
        json=sample_expense_data
    )
    
    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == sample_expense_data["amount"]
```

## 🔧 Configuration

Test configuration is in `pytest.ini`:

- Test discovery patterns
- Coverage settings
- Asyncio mode
- Markers
- Output formatting

## 📊 Coverage Reports

After running tests with coverage:

```bash
pytest --cov=app --cov-report=html
```

Open the coverage report:
```bash
open htmlcov/index.html
```

## 🐛 Debugging Tests

### Run with PDB (Python debugger)
```bash
pytest --pdb
```

### Run with output capture disabled
```bash
pytest -s
```

### Run with warnings shown
```bash
pytest -W default
```

## 🎯 Test Goals

- **Unit tests**: Aim for 90%+ coverage
- **Integration tests**: Cover all CRUD operations
- **API tests**: Cover all endpoints and status codes
- **Edge cases**: Test validation, errors, and boundaries
- **Security**: Test authentication, authorization, and input validation

## 📚 Resources

- [pytest documentation](https://docs.pytest.org/)
- [pytest-asyncio documentation](https://pytest-asyncio.readthedocs.io/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy async testing](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)

