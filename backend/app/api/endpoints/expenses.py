"""
Expense endpoints for managing personal expenses
"""

from datetime import date
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.dependencies import (
    get_current_verified_user,
    PaginationParams,
    verify_resource_ownership,
)
from app.crud import expense as expense_crud
from app.crud import category as category_crud
from app.schemas.expense import (
    ExpenseCreate,
    ExpenseUpdate,
    ExpenseWithCategory,
    ExpenseList,
    ExpenseSummary,
    PaymentMethodEnum,
)
from app.schemas.user import Message
from app.models.user import User

# Import cache invalidation helper
from app.api.endpoints.reports import invalidate_user_reports_cache


router = APIRouter(prefix="/expenses", tags=["Expenses"])


# ============================================
# LIST EXPENSES
# ============================================

@router.get("", response_model=ExpenseList)
async def list_expenses(
    # Date filters
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Month"),
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Year"),
    # Category filter
    category_id: Optional[int] = Query(None, gt=0, description="Category ID"),
    # Amount filters
    min_amount: Optional[float] = Query(None, ge=0, description="Min amount"),
    max_amount: Optional[float] = Query(None, ge=0, description="Max amount"),
    # Payment method filter
    payment_method: Optional[PaymentMethodEnum] = Query(
        None, description="Payment method"
    ),
    # Include deleted
    include_deleted: bool = Query(
        default=False, description="Include soft-deleted expenses"
    ),
    # Pagination
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List expenses with advanced filtering

    - Supports filtering by date range, month, category, amount, payment method
    - Supports pagination
    - Optional: include soft-deleted expenses
    """
    # Build filters based on provided parameters
    if date_from and date_to:
        expenses = await expense_crud.get_by_date_range(
            db=db,
            user_id=current_user.id,
            date_from=date_from,
            date_to=date_to,
            skip=pagination.skip,
            limit=pagination.limit,
        )
    elif month and year:
        expenses = await expense_crud.get_by_month(
            db=db, user_id=current_user.id, month=month, year=year
        )
        # Apply pagination
        expenses = expenses[
            pagination.skip:pagination.skip + pagination.limit
        ]
    elif category_id:
        expenses = await expense_crud.get_by_category(
            db=db,
            user_id=current_user.id,
            category_id=category_id,
            skip=pagination.skip,
            limit=pagination.limit,
        )
    elif payment_method:
        expenses = await expense_crud.get_by_payment_method(
            db=db,
            user_id=current_user.id,
            payment_method=payment_method,
            skip=pagination.skip,
            limit=pagination.limit,
        )
    else:
        expenses = await expense_crud.get_all(
            db=db,
            user_id=current_user.id,
            skip=pagination.skip,
            limit=pagination.limit,
            include_deleted=include_deleted,
        )

    # Get total count
    total = await expense_crud.count_all(
        db=db, user_id=current_user.id, include_deleted=include_deleted
    )

    # Calculate total amount
    total_amount = sum(float(exp.amount) for exp in expenses)

    return ExpenseList(
        expenses=[
            ExpenseWithCategory.model_validate(exp) for exp in expenses
        ],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        total_pages=(total + pagination.page_size - 1) // pagination.page_size,
        total_amount=total_amount,
    )


# ============================================
# GET EXPENSE
# ============================================

@router.get("/{expense_id}", response_model=ExpenseWithCategory)
async def get_expense(
    expense_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific expense by ID

    - Returns expense with category details
    - Only returns user's own expenses
    """
    expense = await expense_crud.get_with_category(
        db=db, expense_id=expense_id, user_id=current_user.id
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    return expense


# ============================================
# CREATE EXPENSE
# ============================================

@router.post(
    "",
    response_model=ExpenseWithCategory,
    status_code=status.HTTP_201_CREATED,
)
async def create_expense(
    expense_data: ExpenseCreate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new expense

    - Validates category exists and is accessible to user
    - Creates expense with provided data
    """
    # Verify category exists and user has access to it
    category = await category_crud.get_by_id(
        db=db, category_id=expense_data.category_id, user_id=current_user.id
    )

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found or not accessible",
        )

    # Create expense
    expense = await expense_crud.create(
        db=db,
        user_id=current_user.id,
        category_id=expense_data.category_id,
        amount=expense_data.amount,
        expense_date=expense_data.date,
        description=expense_data.description,
        payment_method=expense_data.payment_method,
    )

    # Invalidate reports cache for this user
    await invalidate_user_reports_cache(current_user.id)

    # Return with category details
    expense_with_category = await expense_crud.get_with_category(
        db=db, expense_id=expense.id, user_id=current_user.id
    )

    return expense_with_category


# ============================================
# UPDATE EXPENSE
# ============================================

@router.put("/{expense_id}", response_model=ExpenseWithCategory)
async def update_expense(
    expense_id: int,
    expense_data: ExpenseUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update an expense

    - Only user's own expenses can be updated
    - Soft-deleted expenses cannot be updated
    """
    # Get expense
    expense = await expense_crud.get_by_id(
        db=db, expense_id=expense_id, user_id=current_user.id
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    # Verify ownership (extra safety check)
    verify_resource_ownership(
        resource_user_id=expense.user_id,
        current_user=current_user,
        resource_type="expense",
    )

    # Check if expense is soft-deleted
    if expense.deleted_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot update deleted expense. Restore it first.",
        )

    # If category is being changed, verify new category exists
    if expense_data.category_id:
        category = await category_crud.get_by_id(
            db=db,
            category_id=expense_data.category_id,
            user_id=current_user.id,
        )
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Category not found or not accessible",
            )

    # Update expense
    update_data = expense_data.model_dump(exclude_unset=True)
    updated_expense = await expense_crud.update(
        db=db, expense=expense, **update_data
    )

    # Invalidate reports cache for this user
    await invalidate_user_reports_cache(current_user.id)

    # Return with category details
    expense_with_category = await expense_crud.get_with_category(
        db=db, expense_id=updated_expense.id, user_id=current_user.id
    )

    return expense_with_category


# ============================================
# DELETE EXPENSE (SOFT DELETE)
# ============================================

@router.delete("/{expense_id}", response_model=Message)
async def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Soft delete an expense

    - Marks expense as deleted but keeps data
    - Can be restored later
    - Only user's own expenses can be deleted
    """
    # Get expense
    expense = await expense_crud.get_by_id(
        db=db, expense_id=expense_id, user_id=current_user.id
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    # Verify ownership
    verify_resource_ownership(
        resource_user_id=expense.user_id,
        current_user=current_user,
        resource_type="expense",
    )

    # Check if already deleted
    if expense.deleted_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expense already deleted",
        )

    # Soft delete
    await expense_crud.soft_delete(db=db, expense=expense)

    # Invalidate reports cache for this user
    await invalidate_user_reports_cache(current_user.id)

    return Message(message="Expense deleted successfully")


# ============================================
# RESTORE EXPENSE
# ============================================

@router.post("/{expense_id}/restore", response_model=ExpenseWithCategory)
async def restore_expense(
    expense_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Restore a soft-deleted expense

    - Restores previously deleted expense
    - Only user's own expenses can be restored
    """
    # Get expense (including deleted ones)
    expense = await expense_crud.get_by_id(
        db=db,
        expense_id=expense_id,
        user_id=current_user.id,
        include_deleted=True,
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    # Verify ownership
    verify_resource_ownership(
        resource_user_id=expense.user_id,
        current_user=current_user,
        resource_type="expense",
    )

    # Check if not deleted
    if not expense.deleted_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expense is not deleted",
        )

    # Restore
    restored_expense = await expense_crud.restore(db=db, expense=expense)

    # Invalidate reports cache for this user
    await invalidate_user_reports_cache(current_user.id)

    # Return with category details
    expense_with_category = await expense_crud.get_with_category(
        db=db, expense_id=restored_expense.id, user_id=current_user.id
    )

    return expense_with_category


# ============================================
# HARD DELETE EXPENSE
# ============================================

@router.delete(
    "/{expense_id}/permanent",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def permanent_delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Permanently delete an expense

    - Completely removes expense from database
    - Cannot be recovered
    - Only user's own expenses can be permanently deleted
    """
    # Get expense (including deleted ones)
    expense = await expense_crud.get_by_id(
        db=db,
        expense_id=expense_id,
        user_id=current_user.id,
        include_deleted=True,
    )

    if not expense:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Expense not found",
        )

    # Verify ownership
    verify_resource_ownership(
        resource_user_id=expense.user_id,
        current_user=current_user,
        resource_type="expense",
    )

    # Permanently delete
    await expense_crud.hard_delete(db=db, expense=expense)

    # Invalidate reports cache for this user
    await invalidate_user_reports_cache(current_user.id)

    return None


# ============================================
# EXPENSE SUMMARY
# ============================================

@router.get("/summary/stats", response_model=ExpenseSummary)
async def get_expense_summary(
    date_from: Optional[date] = Query(None, description="Start date"),
    date_to: Optional[date] = Query(None, description="End date"),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get expense summary statistics

    - Returns total, average, min, max amounts
    - Optional date range filter
    """
    stats = await expense_crud.get_summary_stats(
        db=db, user_id=current_user.id, date_from=date_from, date_to=date_to
    )

    return ExpenseSummary(
        total_expenses=stats["total_expenses"],
        total_amount=stats["total_amount"],
        average_amount=stats["average_amount"],
        min_amount=stats["min_amount"],
        max_amount=stats["max_amount"],
        period_start=date_from,
        period_end=date_to,
    )
