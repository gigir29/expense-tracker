"""
Category endpoints for managing expense categories
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.dependencies import (
    get_current_verified_user,
    PaginationParams,
    verify_resource_ownership,
)
from app.crud import category as category_crud
from app.schemas.category import (
    CategoryCreate,
    CategoryUpdate,
    CategoryResponse,
    CategoryWithExpenseCount,
    CategoryList,
)
from app.models.user import User


router = APIRouter(prefix="/categories", tags=["Categories"])


# ============================================
# LIST CATEGORIES
# ============================================

@router.get("", response_model=CategoryList)
async def list_categories(
    include_system: bool = Query(
        default=True, description="Include system categories"
    ),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all categories accessible to the user

    - Returns system categories + user's custom categories
    - Supports pagination
    - Optional: include/exclude system categories
    """
    if include_system:
        # Get all categories (system + user's own)
        categories = await category_crud.get_all(
            db=db,
            user_id=current_user.id,
            skip=pagination.skip,
            limit=pagination.limit,
        )
        total = await category_crud.count_all(db=db, user_id=current_user.id)
    else:
        # Get only user's custom categories
        categories = await category_crud.get_user_categories(
            db=db, user_id=current_user.id
        )
        total = await category_crud.count_user_categories(
            db=db, user_id=current_user.id
        )

    return CategoryList(
        categories=[
            CategoryResponse.model_validate(cat) for cat in categories
        ],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )


@router.get("/with-counts", response_model=list[CategoryWithExpenseCount])
async def list_categories_with_expense_counts(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List categories with expense counts

    - Returns categories with the number of expenses in each
    - Useful for statistics and UI display
    """
    categories_data = await category_crud.get_with_expense_count(
        db=db,
        user_id=current_user.id,
        skip=pagination.skip,
        limit=pagination.limit,
    )

    return [
        CategoryWithExpenseCount(
            **CategoryResponse.model_validate(item["category"]).model_dump(),
            expense_count=item["expense_count"],
        )
        for item in categories_data
    ]


# ============================================
# GET CATEGORY
# ============================================

@router.get("/{category_id}", response_model=CategoryResponse)
async def get_category(
    category_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific category by ID

    - Returns category if it's a system category or belongs to the user
    """
    category = await category_crud.get_by_id(
        db=db, category_id=category_id, user_id=current_user.id
    )

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    return category


# ============================================
# CREATE CATEGORY
# ============================================

@router.post(
    "",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new custom category

    - Only creates user-specific categories
    - Category name must be unique for the user
    """
    # Check if category name already exists for this user
    existing = await category_crud.exists_by_name(
        db=db, name=category_data.name, user_id=current_user.id
    )

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category with this name already exists",
        )

    # Create category
    category = await category_crud.create(
        db=db,
        name=category_data.name,
        user_id=current_user.id,
        color=category_data.color,
        icon=category_data.icon,
    )

    return category


# ============================================
# UPDATE CATEGORY
# ============================================

@router.put("/{category_id}", response_model=CategoryResponse)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update a custom category

    - Only user's own categories can be updated
    - System categories cannot be modified
    """
    # Get category
    category = await category_crud.get_by_id(db=db, category_id=category_id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    # Check if it's a system category
    if category.is_system:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="System categories cannot be modified",
        )

    # Verify ownership
    verify_resource_ownership(
        resource_user_id=category.user_id,
        current_user=current_user,
        resource_type="category",
    )

    # Check if new name conflicts with existing category
    if category_data.name and category_data.name != category.name:
        existing = await category_crud.exists_by_name(
            db=db, name=category_data.name, user_id=current_user.id
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Category with this name already exists",
            )

    # Update category
    update_data = category_data.model_dump(exclude_unset=True)
    updated_category = await category_crud.update(
        db=db, category=category, **update_data
    )

    return updated_category


# ============================================
# DELETE CATEGORY
# ============================================

@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a custom category

    - Only user's own categories can be deleted
    - System categories cannot be deleted
    - Will fail if category has associated expenses
    """
    # Get category
    category = await category_crud.get_by_id(db=db, category_id=category_id)

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
        )

    # Check if it's a system category
    if category.is_system:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="System categories cannot be deleted",
        )

    # Verify ownership
    verify_resource_ownership(
        resource_user_id=category.user_id,
        current_user=current_user,
        resource_type="category",
    )

    # Try to delete (will fail if there are associated expenses)
    try:
        await category_crud.delete(db=db, category=category)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Cannot delete category with associated expenses. "
                "Please delete or reassign expenses first."
            ),
        ) from e

    return None


# ============================================
# SEARCH CATEGORIES
# ============================================

@router.get("/search/", response_model=list[CategoryResponse])
async def search_categories(
    q: str = Query(..., min_length=1, description="Search term"),
    limit: int = Query(default=10, ge=1, le=50),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Search categories by name

    - Searches in both system and user categories
    - Returns matching categories
    """
    categories = await category_crud.search_categories(
        db=db, search_term=q, user_id=current_user.id, limit=limit
    )

    return [CategoryResponse.model_validate(cat) for cat in categories]
