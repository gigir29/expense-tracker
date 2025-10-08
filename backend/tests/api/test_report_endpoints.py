"""
API tests for report and analytics endpoints
"""

import pytest
from datetime import date
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.category import Category
from app.models.expense import Expense


# ============================================
# MONTHLY REPORT TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting monthly report with data

    - Should return summary statistics
    - Should return expenses by category
    - Should return expenses by payment method
    - Should return daily totals
    """
    # Create expenses for January 2024
    for i in range(5):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=100.00 + i * 10,
                date=date(2024, 1, i + 1),
                payment_method="cash",
            )
        )

    await db_session.commit()

    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2024")

    assert response.status_code == 200
    data = response.json()

    # Check structure
    assert "month" in data
    assert "year" in data
    assert "summary" in data
    assert "by_category" in data
    assert "by_payment_method" in data

    # Check values
    assert data["month"] == 1
    assert data["year"] == 2024
    assert data["summary"]["total_expenses"] == 5


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_empty(authenticated_client: AsyncClient):
    """
    Test getting monthly report with no expenses

    - Should return zero statistics
    """
    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2024")

    assert response.status_code == 200
    data = response.json()

    assert data["summary"]["total_expenses"] == 0
    assert data["summary"]["total_amount"] == 0.0


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_invalid_month(authenticated_client: AsyncClient):
    """
    Test monthly report with invalid month

    - Should return 422 validation error
    """
    # Month out of range
    response = await authenticated_client.get("/api/reports/monthly?month=13&year=2024")
    assert response.status_code == 422

    response = await authenticated_client.get("/api/reports/monthly?month=0&year=2024")
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_invalid_year(authenticated_client: AsyncClient):
    """
    Test monthly report with invalid year

    - Should return 422 validation error
    """
    response = await authenticated_client.get("/api/reports/monthly?month=1&year=1999")
    assert response.status_code == 422

    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2101")
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_missing_params(authenticated_client: AsyncClient):
    """
    Test monthly report without required parameters

    - Should return 422 validation error
    """
    # Missing month
    response = await authenticated_client.get("/api/reports/monthly?year=2024")
    assert response.status_code == 422

    # Missing year
    response = await authenticated_client.get("/api/reports/monthly?month=1")
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_multiple_categories(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test monthly report with multiple categories

    - Should group expenses by category correctly
    """
    # Create categories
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

    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2024")

    assert response.status_code == 200
    data = response.json()

    assert len(data["by_category"]) == 2


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_excludes_deleted(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that monthly report excludes soft-deleted expenses

    - Should not include deleted expenses in stats
    """
    from datetime import datetime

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

    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2024")

    assert response.status_code == 200
    data = response.json()

    assert data["summary"]["total_expenses"] == 1
    assert data["summary"]["total_amount"] == 50.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_monthly_report_unauthenticated(client: AsyncClient):
    """
    Test monthly report without authentication

    - Should return 401 status
    """
    response = await client.get("/api/reports/monthly?month=1&year=2024")

    assert response.status_code == 401


# ============================================
# DATE RANGE REPORT TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_date_range_report_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting date range report

    - Should return expenses within date range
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

    response = await authenticated_client.get(
        "/api/reports/date-range?start_date=2024-01-10&end_date=2024-01-20"
    )

    assert response.status_code == 200
    data = response.json()

    # Should only include the expense on 2024-01-15
    assert data["summary"]["total_expenses"] == 1


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_date_range_report_invalid_range(authenticated_client: AsyncClient):
    """
    Test date range report with invalid range

    - Start date after end date should fail
    """
    response = await authenticated_client.get(
        "/api/reports/date-range?start_date=2024-01-20&end_date=2024-01-10"
    )

    assert response.status_code in [400, 422]


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_date_range_report_missing_params(authenticated_client: AsyncClient):
    """
    Test date range report without required parameters

    - Should return 422 validation error
    """
    # Missing end_date
    response = await authenticated_client.get(
        "/api/reports/date-range?start_date=2024-01-01"
    )
    assert response.status_code == 422

    # Missing start_date
    response = await authenticated_client.get("/api/reports/date-range?end_date=2024-01-31")
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_date_range_report_unauthenticated(client: AsyncClient):
    """
    Test date range report without authentication

    - Should return 401 status
    """
    response = await client.get(
        "/api/reports/date-range?start_date=2024-01-01&end_date=2024-01-31"
    )

    assert response.status_code == 401


# ============================================
# STATISTICS TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_get_statistics_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting general statistics

    - Should return overall stats
    """
    # Create expenses
    for i in range(10):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=100.00 + i * 10,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )

    await db_session.commit()

    response = await authenticated_client.get("/api/reports/statistics")

    assert response.status_code == 200
    data = response.json()

    assert data["total_expenses"] == 10
    assert data["total_amount"] > 0


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_get_statistics_with_date_filter(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting statistics with date filter

    - Should filter by date range
    """
    # Create expenses on different dates
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=100.00,
            date=date(2024, 2, 1),
            payment_method="cash",
        )
    )

    await db_session.commit()

    response = await authenticated_client.get(
        "/api/reports/statistics?date_from=2024-01-01&date_to=2024-01-31"
    )

    assert response.status_code == 200
    data = response.json()

    # Should only include January expense
    assert data["total_expenses"] == 1
    assert data["total_amount"] == 50.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_get_statistics_empty(authenticated_client: AsyncClient):
    """
    Test getting statistics with no expenses

    - Should return zero stats
    """
    response = await authenticated_client.get("/api/reports/statistics")

    assert response.status_code == 200
    data = response.json()

    assert data["total_expenses"] == 0
    assert data["total_amount"] == 0.0


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_get_statistics_unauthenticated(client: AsyncClient):
    """
    Test getting statistics without authentication

    - Should return 401 status
    """
    response = await client.get("/api/reports/statistics")

    assert response.status_code == 401


# ============================================
# CATEGORY ANALYSIS TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_category_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting expenses grouped by category

    - Should return total amount and count per category
    """
    # Create categories
    cat1 = Category(name="Food", color="#FF0000", is_system=True)
    cat2 = Category(name="Transport", color="#00FF00", is_system=True)
    db_session.add_all([cat1, cat2])
    await db_session.commit()
    await db_session.refresh(cat1)
    await db_session.refresh(cat2)

    # Create expenses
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

    response = await authenticated_client.get("/api/reports/by-category")

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 2
    # Find Food category
    food_data = next((item for item in data if item["category_name"] == "Food"), None)
    assert food_data is not None
    assert food_data["expense_count"] == 3
    assert food_data["total_amount"] == 150.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_category_with_date_filter(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test category analysis with date filter

    - Should filter by date range
    """
    # Create expenses on different dates
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=100.00,
            date=date(2024, 2, 1),
            payment_method="cash",
        )
    )

    await db_session.commit()

    response = await authenticated_client.get(
        "/api/reports/by-category?date_from=2024-01-01&date_to=2024-01-31"
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["total_amount"] == 50.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_category_empty(authenticated_client: AsyncClient):
    """
    Test category analysis with no expenses

    - Should return empty list
    """
    response = await authenticated_client.get("/api/reports/by-category")

    assert response.status_code == 200
    data = response.json()

    assert data == []


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_category_unauthenticated(client: AsyncClient):
    """
    Test category analysis without authentication

    - Should return 401 status
    """
    response = await client.get("/api/reports/by-category")

    assert response.status_code == 401


# ============================================
# PAYMENT METHOD ANALYSIS TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_payment_method_success(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting expenses grouped by payment method

    - Should return total amount and count per method
    """
    # Create expenses with different payment methods
    methods = ["cash", "credit_card", "debit_card"]

    for method in methods:
        for i in range(2):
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

    response = await authenticated_client.get("/api/reports/by-payment-method")

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 3
    # Find cash method
    cash_data = next((item for item in data if item["payment_method"] == "cash"), None)
    assert cash_data is not None
    assert cash_data["expense_count"] == 2
    assert cash_data["total_amount"] == 100.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_payment_method_with_date_filter(
    authenticated_client: AsyncClient,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test payment method analysis with date filter

    - Should filter by date range
    """
    # Create expenses on different dates
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=100.00,
            date=date(2024, 2, 1),
            payment_method="cash",
        )
    )

    await db_session.commit()

    response = await authenticated_client.get(
        "/api/reports/by-payment-method?date_from=2024-01-01&date_to=2024-01-31"
    )

    assert response.status_code == 200
    data = response.json()

    assert len(data) == 1
    assert data[0]["total_amount"] == 50.00


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_payment_method_empty(authenticated_client: AsyncClient):
    """
    Test payment method analysis with no expenses

    - Should return empty list
    """
    response = await authenticated_client.get("/api/reports/by-payment-method")

    assert response.status_code == 200
    data = response.json()

    assert data == []


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_expenses_by_payment_method_unauthenticated(client: AsyncClient):
    """
    Test payment method analysis without authentication

    - Should return 401 status
    """
    response = await client.get("/api/reports/by-payment-method")

    assert response.status_code == 401


# ============================================
# USER ISOLATION TESTS
# ============================================


@pytest.mark.api
@pytest.mark.report
@pytest.mark.asyncio
async def test_reports_user_isolation(
    authenticated_client: AsyncClient,
    other_user: User,
    system_category: Category,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that reports only show current user's data

    - Should not include other users' expenses in reports
    """
    # Create expense for test_user
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=50.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    # Create expense for other_user
    db_session.add(
        Expense(
            user_id=other_user.id,
            category_id=system_category.id,
            amount=100.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )

    await db_session.commit()

    # Check monthly report
    response = await authenticated_client.get("/api/reports/monthly?month=1&year=2024")
    assert response.status_code == 200
    data = response.json()
    assert data["summary"]["total_expenses"] == 1
    assert data["summary"]["total_amount"] == 50.00

    # Check statistics
    response = await authenticated_client.get("/api/reports/statistics")
    assert response.status_code == 200
    data = response.json()
    assert data["total_expenses"] == 1
    assert data["total_amount"] == 50.00

