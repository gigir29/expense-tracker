"""
API tests for expense endpoints
"""

import pytest
from datetime import date, datetime, timedelta
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.category import Category
from app.models.expense import Expense


# ============================================
# CREATE EXPENSE TESTS
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_success(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test successful expense creation

    - Should create new expense
    - Should return 201 status
    - Should return expense with category details
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "description": "Lunch at restaurant",
        "payment_method": "credit_card",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 201
    data = response.json()

    assert data["amount"] == expense_data["amount"]
    assert data["description"] == expense_data["description"]
    assert data["payment_method"] == expense_data["payment_method"]
    assert "id" in data
    assert "category" in data
    assert data["category"]["id"] == system_category.id


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_minimal_data(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with minimal required data

    - Description should be optional
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 25.50,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 201
    data = response.json()
    assert data["amount"] == expense_data["amount"]


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_missing_required_fields(authenticated_client: AsyncClient):
    """
    Test expense creation with missing required fields

    - Should return 422 validation error
    """
    # Missing category_id
    response = await authenticated_client.post(
        "/api/expenses",
        json={
            "amount": 50.00,
            "date": "2024-01-15",
            "payment_method": "cash",
        },
    )
    assert response.status_code == 422

    # Missing amount
    response = await authenticated_client.post(
        "/api/expenses",
        json={
            "category_id": 1,
            "date": "2024-01-15",
            "payment_method": "cash",
        },
    )
    assert response.status_code == 422

    # Missing date
    response = await authenticated_client.post(
        "/api/expenses",
        json={
            "category_id": 1,
            "amount": 50.00,
            "payment_method": "cash",
        },
    )
    assert response.status_code == 422

    # Missing payment_method
    response = await authenticated_client.post(
        "/api/expenses",
        json={
            "category_id": 1,
            "amount": 50.00,
            "date": "2024-01-15",
        },
    )
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_invalid_category(authenticated_client: AsyncClient):
    """
    Test expense creation with non-existent category

    - Should return 404 status
    """
    expense_data = {
        "category_id": 99999,  # Non-existent category
        "amount": 50.00,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_negative_amount(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with negative amount

    - Should return 422 validation error
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": -50.00,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_zero_amount(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with zero amount

    - Should return 422 validation error
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 0.00,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_invalid_date_format(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with invalid date format

    - Should return 422 validation error
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "invalid-date",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_future_date(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with future date

    - Could allow or reject depending on policy
    """
    future_date = (date.today() + timedelta(days=365)).isoformat()
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": future_date,
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    # Could be 201 (allowed) or 422 (rejected)
    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_invalid_payment_method(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with invalid payment method

    - Should return 422 validation error
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "payment_method": "invalid_method",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_all_payment_methods(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with all valid payment methods

    - Should accept: cash, credit_card, debit_card, bank_transfer, other
    """
    valid_methods = ["cash", "credit_card", "debit_card", "bank_transfer", "other"]

    for method in valid_methods:
        expense_data = {
            "category_id": system_category.id,
            "amount": 50.00,
            "date": "2024-01-15",
            "payment_method": method,
            "description": f"Test {method}",
        }

        response = await authenticated_client.post("/api/expenses", json=expense_data)
        assert response.status_code == 201, f"Failed for payment method: {method}"


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_very_large_amount(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with very large amount

    - Should handle large numbers within decimal limits
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 999999.99,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_long_description(
    authenticated_client: AsyncClient,
    system_category: Category,
):
    """
    Test expense creation with very long description

    - Should either accept (within limits) or reject
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "payment_method": "cash",
        "description": "A" * 1000,  # Very long description
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_unauthenticated(client: AsyncClient, system_category: Category):
    """
    Test expense creation without authentication

    - Should return 401 status
    """
    expense_data = {
        "category_id": system_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await client.post("/api/expenses", json=expense_data)

    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_with_user_category(
    authenticated_client: AsyncClient,
    user_category: Category,
):
    """
    Test expense creation with user-defined category

    - Should work with both system and user categories
    """
    expense_data = {
        "category_id": user_category.id,
        "amount": 75.00,
        "date": "2024-01-15",
        "payment_method": "credit_card",
        "description": "Custom category expense",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 201
    data = response.json()
    assert data["category"]["id"] == user_category.id


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_create_expense_another_user_category(
    authenticated_client: AsyncClient,
    other_user: User,
    db_session: AsyncSession,
):
    """
    Test expense creation with another user's category

    - Should return 404 (category not accessible)
    """
    # Create category for other user
    other_category = Category(
        name="Other User Category",
        user_id=other_user.id,
        color="#AAAAAA",
        is_system=False,
    )
    db_session.add(other_category)
    await db_session.commit()
    await db_session.refresh(other_category)

    expense_data = {
        "category_id": other_category.id,
        "amount": 50.00,
        "date": "2024-01-15",
        "payment_method": "cash",
    }

    response = await authenticated_client.post("/api/expenses", json=expense_data)

    assert response.status_code == 404


# ============================================
# LIST EXPENSES TESTS
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_empty(authenticated_client: AsyncClient):
    """
    Test listing expenses when none exist

    - Should return empty list
    """
    response = await authenticated_client.get("/api/expenses")

    assert response.status_code == 200
    data = response.json()
    assert "expenses" in data
    assert data["expenses"] == []
    assert data["total"] == 0


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_with_data(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test listing expenses with data

    - Should return all user's expenses
    """
    # Create multiple expenses
    expenses = []
    for i in range(5):
        expense = Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00 + i,
            date=date(2024, 1, i + 1),
            payment_method="cash",
            description=f"Expense {i+1}",
        )
        db_session.add(expense)
        expenses.append(expense)

    await db_session.commit()

    response = await authenticated_client.get("/api/expenses")

    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 5
    assert data["total"] == 5


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_pagination(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test listing expenses with pagination

    - Should respect page and page_size parameters
    """
    # Create 15 expenses
    for i in range(15):
        expense = Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00 + i,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
        db_session.add(expense)

    await db_session.commit()

    # Get first page
    response = await authenticated_client.get("/api/expenses?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 10
    assert data["total"] == 15
    assert data["page"] == 1

    # Get second page
    response = await authenticated_client.get("/api/expenses?page=2&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 5
    assert data["total"] == 15
    assert data["page"] == 2


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_filter_by_category(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test filtering expenses by category

    - Should return only expenses from specified category
    """
    # Create two categories
    cat1 = Category(name="Food", color="#FF0000", is_system=True)
    cat2 = Category(name="Transport", color="#00FF00", is_system=True)
    db_session.add_all([cat1, cat2])
    await db_session.commit()
    await db_session.refresh(cat1)
    await db_session.refresh(cat2)

    # Create expenses for each category
    for i in range(3):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=cat1.id,
                amount=50.00,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )
    for i in range(2):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=cat2.id,
                amount=30.00,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )

    await db_session.commit()

    # Filter by cat1
    response = await authenticated_client.get(f"/api/expenses?category_id={cat1.id}")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 3
    assert all(e["category"]["id"] == cat1.id for e in data["expenses"])


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_filter_by_date_range(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test filtering expenses by date range

    - Should return only expenses within date range
    """
    # Create expenses on different dates
    dates = [
        date(2024, 1, 5),
        date(2024, 1, 15),
        date(2024, 1, 25),
    ]

    for d in dates:
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=50.00,
                date=d,
                payment_method="cash",
            )
        )

    await db_session.commit()

    # Filter for mid-January
    response = await authenticated_client.get(
        "/api/expenses?date_from=2024-01-10&date_to=2024-01-20"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 1


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_filter_by_payment_method(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test filtering expenses by payment method

    - Should return only expenses with specified payment method
    """
    # Create expenses with different payment methods
    methods = ["cash", "credit_card", "debit_card"]

    for method in methods:
        for _ in range(2):
            db_session.add(
                Expense(
                    user_id=test_user.id,
                    category_id=system_category.id,
                    amount=50.00,
                    date=date(2024, 1, 1),
                    payment_method=method,
                )
            )

    await db_session.commit()

    # Filter for credit_card
    response = await authenticated_client.get("/api/expenses?payment_method=credit_card")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 2
    assert all(e["payment_method"] == "credit_card" for e in data["expenses"])


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_exclude_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that deleted expenses are excluded by default

    - Should not return soft-deleted expenses
    """
    # Create normal expense
    expense1 = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 1),
        payment_method="cash",
    )
    # Create deleted expense
    expense2 = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=30.00,
        date=date(2024, 1, 1),
        payment_method="cash",
        deleted_at=datetime.now(),
    )

    db_session.add_all([expense1, expense2])
    await db_session.commit()

    response = await authenticated_client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 1


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_unauthenticated(client: AsyncClient):
    """
    Test listing expenses without authentication

    - Should return 401 status
    """
    response = await client.get("/api/expenses")

    assert response.status_code == 401


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_list_expenses_isolation(
    authenticated_client: AsyncClient,
    other_user: User,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that users only see their own expenses

    - Should not return other users' expenses
    """
    # Create expense for test_user
    expense1 = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 1),
        payment_method="cash",
    )
    # Create expense for other_user
    expense2 = Expense(
        user_id=other_user.id,
        category_id=system_category.id,
        amount=30.00,
        date=date(2024, 1, 1),
        payment_method="cash",
    )

    db_session.add_all([expense1, expense2])
    await db_session.commit()

    response = await authenticated_client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 1
    assert data["expenses"][0]["id"] == expense1.id


# ============================================
# UPDATE EXPENSE TESTS
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test successful expense update

    - Should update expense
    - Should return updated data
    """
    # Create expense
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        description="Original description",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    # Update expense
    update_data = {
        "amount": 75.00,
        "description": "Updated description",
    }

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 75.00
    assert data["description"] == "Updated description"


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_partial(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test partial expense update

    - Should update only specified fields
    - Should keep other fields unchanged
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        description="Original",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    # Update only amount
    update_data = {"amount": 100.00}

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 100.00
    assert data["description"] == "Original"  # Unchanged


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_all_fields(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating all expense fields

    - Should update category, amount, date, payment_method, description
    """
    # Create two categories
    cat1 = Category(name="Food", color="#FF0000", is_system=True)
    cat2 = Category(name="Transport", color="#00FF00", is_system=True)
    db_session.add_all([cat1, cat2])
    await db_session.commit()
    await db_session.refresh(cat1)
    await db_session.refresh(cat2)

    # Create expense
    expense = Expense(
        user_id=test_user.id,
        category_id=cat1.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        description="Original",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    # Update all fields
    update_data = {
        "category_id": cat2.id,
        "amount": 100.00,
        "date": "2024-01-20",
        "payment_method": "credit_card",
        "description": "Updated",
    }

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["category"]["id"] == cat2.id
    assert data["amount"] == 100.00
    assert data["payment_method"] == "credit_card"
    assert data["description"] == "Updated"


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_nonexistent(authenticated_client: AsyncClient):
    """
    Test updating non-existent expense

    - Should return 404 status
    """
    update_data = {"amount": 100.00}

    response = await authenticated_client.put("/api/expenses/99999", json=update_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_another_user(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test updating another user's expense

    - Should return 404 (not accessible)
    """
    # Create expense for other user
    expense = Expense(
        user_id=other_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    update_data = {"amount": 100.00}

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating soft-deleted expense

    - Should return 400 or reject update
    """
    # Create deleted expense
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    update_data = {"amount": 100.00}

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_invalid_category(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating expense with invalid category

    - Should return 404 status
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    update_data = {"category_id": 99999}

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_negative_amount(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating expense with negative amount

    - Should return 422 validation error
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    update_data = {"amount": -50.00}

    response = await authenticated_client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_update_expense_unauthenticated(
    client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating expense without authentication

    - Should return 401 status
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    update_data = {"amount": 100.00}

    response = await client.put(f"/api/expenses/{expense.id}", json=update_data)

    assert response.status_code == 401


# ============================================
# DELETE EXPENSE TESTS (SOFT DELETE)
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test successful expense soft deletion

    - Should mark expense as deleted
    - Should return success message
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.delete(f"/api/expenses/{expense.id}")

    assert response.status_code == 200
    data = response.json()
    assert "message" in data


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_not_in_list(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that soft-deleted expense is not in listing

    - Should not appear in regular GET /expenses
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    # Delete expense
    await authenticated_client.delete(f"/api/expenses/{expense.id}")

    # List expenses
    response = await authenticated_client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 0


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_nonexistent(authenticated_client: AsyncClient):
    """
    Test deleting non-existent expense

    - Should return 404 status
    """
    response = await authenticated_client.delete("/api/expenses/99999")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_another_user(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test deleting another user's expense

    - Should return 404 (not accessible)
    """
    expense = Expense(
        user_id=other_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.delete(f"/api/expenses/{expense.id}")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_already_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test deleting already deleted expense

    - Should return 400 or error
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.delete(f"/api/expenses/{expense.id}")

    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_delete_expense_unauthenticated(
    client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test deleting expense without authentication

    - Should return 401 status
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await client.delete(f"/api/expenses/{expense.id}")

    assert response.status_code == 401


# ============================================
# RESTORE EXPENSE TESTS
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test successful expense restoration

    - Should restore soft-deleted expense
    - Should return restored expense
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.post(f"/api/expenses/{expense.id}/restore")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == expense.id


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_in_list(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that restored expense appears in listing

    - Should appear in GET /expenses after restoration
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    # Restore expense
    await authenticated_client.post(f"/api/expenses/{expense.id}/restore")

    # List expenses
    response = await authenticated_client.get("/api/expenses")
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 1
    assert data["expenses"][0]["id"] == expense.id


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_not_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test restoring expense that is not deleted

    - Should return 400 or error
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.post(f"/api/expenses/{expense.id}/restore")

    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_nonexistent(authenticated_client: AsyncClient):
    """
    Test restoring non-existent expense

    - Should return 404 status
    """
    response = await authenticated_client.post("/api/expenses/99999/restore")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_another_user(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test restoring another user's expense

    - Should return 404 (not accessible)
    """
    expense = Expense(
        user_id=other_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await authenticated_client.post(f"/api/expenses/{expense.id}/restore")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_restore_expense_unauthenticated(
    client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test restoring expense without authentication

    - Should return 401 status
    """
    expense = Expense(
        user_id=test_user.id,
        category_id=system_category.id,
        amount=50.00,
        date=date(2024, 1, 15),
        payment_method="cash",
        deleted_at=datetime.now(),
    )
    db_session.add(expense)
    await db_session.commit()
    await db_session.refresh(expense)

    response = await client.post(f"/api/expenses/{expense.id}/restore")

    assert response.status_code == 401


# ============================================
# GET EXPENSE SUMMARY TESTS
# ============================================


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_get_expense_summary_empty(authenticated_client: AsyncClient):
    """
    Test getting expense summary with no expenses

    - Should return zero stats
    """
    response = await authenticated_client.get("/api/expenses/summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_expenses"] == 0
    assert data["total_amount"] == 0.0


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_get_expense_summary_with_data(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting expense summary with data

    - Should return correct aggregated stats
    """
    # Create expenses with different amounts
    amounts = [10.00, 20.00, 30.00, 40.00, 50.00]
    for amount in amounts:
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=amount,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )

    await db_session.commit()

    response = await authenticated_client.get("/api/expenses/summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_expenses"] == 5
    assert data["total_amount"] == 150.00
    assert data["average_amount"] == 30.00
    assert data["min_amount"] == 10.00
    assert data["max_amount"] == 50.00


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_get_expense_summary_excludes_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that summary excludes soft-deleted expenses

    - Should not include deleted expenses in stats
    """
    # Create normal expense
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    # Create deleted expense
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=100.00,
            date=date(2024, 1, 1),
            payment_method="cash",
            deleted_at=datetime.now(),
        )
    )

    await db_session.commit()

    response = await authenticated_client.get("/api/expenses/summary")

    assert response.status_code == 200
    data = response.json()
    assert data["total_expenses"] == 1
    assert data["total_amount"] == 50.00


@pytest.mark.api
@pytest.mark.expense
@pytest.mark.asyncio
async def test_get_expense_summary_unauthenticated(client: AsyncClient):
    """
    Test getting expense summary without authentication

    - Should return 401 status
    """
    response = await client.get("/api/expenses/summary")

    assert response.status_code == 401

