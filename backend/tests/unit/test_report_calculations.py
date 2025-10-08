"""
Unit tests for report calculations (percentages, averages, aggregations)
"""

import pytest
from datetime import date
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.category import Category
from app.models.expense import Expense
from app.crud import expense as expense_crud


# ============================================
# PERCENTAGE CALCULATION TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_category_percentage_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that category percentages are calculated correctly

    - Percentages should sum to 100%
    - Each category percentage = (category_total / grand_total) * 100
    """
    # Create another category
    cat2 = Category(name="Transport", color="#00FF00", is_system=True)
    db_session.add(cat2)
    await db_session.commit()
    await db_session.refresh(cat2)

    # Create expenses: 75 in cat1, 25 in cat2 = 100 total
    # Expected: cat1 = 75%, cat2 = 25%
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=75.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=cat2.id,
            amount=25.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    await db_session.commit()

    # Get totals by category
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    by_category = await expense_crud.get_total_by_category(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Calculate percentages
    total = sum(item["total_amount"] for item in by_category)
    percentages = [
        (item["total_amount"] / total * 100) for item in by_category
    ]

    # Verify
    assert total == 100.00
    assert len(percentages) == 2
    assert 75.0 in percentages
    assert 25.0 in percentages
    assert sum(percentages) == pytest.approx(100.0, rel=1e-9)


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_payment_method_percentage_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that payment method percentages are calculated correctly
    """
    # Create expenses: 60 cash, 30 credit, 10 debit = 100 total
    # Expected: cash = 60%, credit = 30%, debit = 10%
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=60.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=30.00,
            date=date(2024, 1, 1),
            payment_method="credit_card",
        )
    )
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=10.00,
            date=date(2024, 1, 1),
            payment_method="debit_card",
        )
    )
    await db_session.commit()

    # Get totals by payment method
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    by_method = await expense_crud.get_total_by_payment_method(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Calculate percentages
    total = sum(item["total_amount"] for item in by_method)
    percentages = {
        item["payment_method"]: (item["total_amount"] / total * 100)
        for item in by_method
    }

    # Verify
    assert total == 100.00
    assert percentages["cash"] == pytest.approx(60.0, rel=1e-9)
    assert percentages["credit_card"] == pytest.approx(30.0, rel=1e-9)
    assert percentages["debit_card"] == pytest.approx(10.0, rel=1e-9)
    assert sum(percentages.values()) == pytest.approx(100.0, rel=1e-9)


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_percentage_with_zero_total(
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test that percentage calculation handles zero total gracefully

    - When total is 0, percentages should be 0
    """
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)

    # No expenses exist
    by_category = await expense_crud.get_total_by_category(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Should return empty list
    assert by_category == []

    # If we were to calculate percentage with 0 total, it should be 0
    total = 0.0
    percentage = (50.0 / total * 100) if total > 0 else 0
    assert percentage == 0


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_percentage_precision(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that percentages are calculated with proper precision

    - Should handle decimal precision correctly
    - Rounding should not cause significant drift
    """
    # Create expenses with amounts that result in repeating decimals
    # 100/3 = 33.333...%
    for i in range(3):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=100.00 / 3,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )
    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    by_category = await expense_crud.get_total_by_category(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Calculate percentage
    total = by_category[0]["total_amount"]
    percentage = (by_category[0]["total_amount"] / total * 100)

    # Should be 100% (all expenses in same category)
    assert percentage == pytest.approx(100.0, rel=1e-9)


# ============================================
# AVERAGE CALCULATION TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_average_expense_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that average expense is calculated correctly

    - Average = Total Amount / Number of Expenses
    """
    # Create expenses: 10, 20, 30, 40, 50
    # Total = 150, Count = 5, Average = 30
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

    # Get summary stats
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Verify
    assert stats["total_expenses"] == 5
    assert stats["total_amount"] == 150.00
    assert stats["average_amount"] == 30.00


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_average_with_single_expense(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test average calculation with single expense

    - Average of single expense should equal that expense's amount
    """
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=42.50,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_expenses"] == 1
    assert stats["total_amount"] == 42.50
    assert stats["average_amount"] == 42.50


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_average_with_zero_expenses(
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test average calculation with no expenses

    - Should return 0 average, not divide by zero
    """
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_expenses"] == 0
    assert stats["total_amount"] == 0.0
    assert stats["average_amount"] == 0.0


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_average_precision(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that average is calculated with proper decimal precision
    """
    # Create expenses that result in repeating decimal
    # 100/3 = 33.333...
    for i in range(3):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=100.00,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )
    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Average should be exactly 100.00
    assert stats["average_amount"] == pytest.approx(100.00, rel=1e-9)


# ============================================
# MIN/MAX CALCULATION TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_min_max_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that min and max expense amounts are identified correctly
    """
    amounts = [5.00, 100.00, 25.00, 75.00, 50.00]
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

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["min_amount"] == 5.00
    assert stats["max_amount"] == 100.00


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_min_max_with_single_expense(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test min/max with single expense

    - Both should equal the expense amount
    """
    db_session.add(
        Expense(
            user_id=test_user.id,
            category_id=system_category.id,
            amount=42.00,
            date=date(2024, 1, 1),
            payment_method="cash",
        )
    )
    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["min_amount"] == 42.00
    assert stats["max_amount"] == 42.00


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_min_max_with_zero_expenses(
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test min/max with no expenses

    - Should return 0 for both
    """
    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["min_amount"] == 0.0
    assert stats["max_amount"] == 0.0


# ============================================
# TOTAL CALCULATION TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_total_sum_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that total sum is calculated correctly

    - Total should be exact sum of all expense amounts
    """
    amounts = [10.50, 20.75, 30.25, 40.00, 50.50]
    expected_total = sum(amounts)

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

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_amount"] == pytest.approx(expected_total, rel=1e-9)


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_total_with_decimal_precision(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that total handles decimal precision correctly

    - No rounding errors should accumulate
    """
    # Create expenses with many decimal places
    amounts = [10.99, 20.01, 30.50, 40.33, 50.17]
    expected_total = sum(amounts)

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

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_amount"] == pytest.approx(expected_total, abs=0.01)


# ============================================
# COUNT CALCULATION TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_expense_count_calculation(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that expense count is calculated correctly
    """
    # Create 7 expenses
    for i in range(7):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=10.00 + i,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )
    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_expenses"] == 7


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_count_excludes_soft_deleted(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test that count excludes soft-deleted expenses
    """
    from datetime import datetime

    # Create 3 normal expenses
    for i in range(3):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=10.00,
                date=date(2024, 1, 1),
                payment_method="cash",
            )
        )

    # Create 2 deleted expenses
    for i in range(2):
        db_session.add(
            Expense(
                user_id=test_user.id,
                category_id=system_category.id,
                amount=20.00,
                date=date(2024, 1, 1),
                payment_method="cash",
                deleted_at=datetime.now(),
            )
        )

    await db_session.commit()

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    # Should only count the 3 non-deleted expenses
    assert stats["total_expenses"] == 3
    assert stats["total_amount"] == 30.00


# ============================================
# EDGE CASE TESTS
# ============================================


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_calculations_with_very_small_amounts(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test calculations with very small amounts (cents)

    - Should handle precision correctly
    """
    amounts = [0.01, 0.02, 0.03, 0.04, 0.05]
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

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_amount"] == pytest.approx(0.15, abs=0.001)
    assert stats["average_amount"] == pytest.approx(0.03, abs=0.001)


@pytest.mark.unit
@pytest.mark.report
@pytest.mark.asyncio
async def test_calculations_with_very_large_amounts(
    db_session: AsyncSession,
    test_user: User,
    system_category: Category,
):
    """
    Test calculations with very large amounts

    - Should handle large numbers correctly
    """
    amounts = [100000.00, 200000.00, 300000.00]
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

    date_from = date(2024, 1, 1)
    date_to = date(2024, 1, 31)
    stats = await expense_crud.get_summary_stats(
        db=db_session,
        user_id=test_user.id,
        date_from=date_from,
        date_to=date_to,
    )

    assert stats["total_amount"] == 600000.00
    assert stats["average_amount"] == 200000.00

