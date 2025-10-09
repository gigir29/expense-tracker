"""
Category endpoints for managing expense categories
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import redis_client, make_cache_key
from app.api.dependencies import (
    get_current_verified_user,
    PaginationParams,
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

@router.get(
    "",
    response_model=CategoryList,
    summary="List categories",
    description="Get all categories accessible to the current user",
    response_description="Paginated list of categories",
)
async def list_categories(
    include_system: bool = Query(
        default=True,
        description="Include system-wide categories in the results"
    ),
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    List all categories accessible to the user.

    Returns a paginated list of categories including:
    - **System categories**: Pre-defined categories available to all users
    - **User categories**: Custom categories created by the current user

    ### Features:
    - Pagination support with configurable page size
    - Option to exclude system categories
    - Redis caching for system categories (1 hour TTL)
    - Separate counts for system and user categories

    ### Access Control:
    - Requires authentication
    - Only returns the current user's custom categories
    - System categories are shared across all users
    """
    if include_system:
        # Try to get system categories from cache
        cache_key = make_cache_key("categories", "system")
        cached_system_cats = await redis_client.get_json(cache_key)

        if cached_system_cats is not None:
            # Got system categories from cache
            system_categories = [
                CategoryResponse(**cat) for cat in cached_system_cats
            ]
        else:
            # Fetch from database
            system_categories_db = await category_crud.get_system_categories(
                db=db
            )
            system_categories = [
                CategoryResponse.model_validate(cat)
                for cat in system_categories_db
            ]
            # Cache for 1 hour
            await redis_client.set_json(
                cache_key,
                [cat.model_dump() for cat in system_categories],
                expire=3600,
            )

        # Get user's custom categories (not cached)
        user_categories_db = await category_crud.get_user_categories(
            db=db, user_id=current_user.id
        )
        user_categories = [
            CategoryResponse.model_validate(cat)
            for cat in user_categories_db
        ]

        # Combine and apply pagination
        all_categories = system_categories + user_categories
        total = len(all_categories)
        system_count = len(system_categories)
        user_count = len(user_categories)

        # Apply pagination manually
        start = pagination.skip
        end = pagination.skip + pagination.limit
        paginated_categories = all_categories[start:end]

        return CategoryList(
            categories=paginated_categories,
            total=total,
            system_count=system_count,
            user_count=user_count,
            page=pagination.page,
            page_size=pagination.page_size,
        )
    else:
        # Get only user's custom categories (not cached)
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
            system_count=0,  # Not including system categories
            user_count=total,  # All are user categories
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
# SEARCH CATEGORIES
# ============================================


@router.get(
    "/search",
    response_model=list[CategoryResponse],
    summary="Search categories",
    description="Search for categories by name",
    response_description="List of matching categories",
)
async def search_categories(
    q: str = Query(
        ...,
        min_length=1,
        description="Search term (minimum 1 character)"
    ),
    limit: int = Query(
        default=10,
        ge=1,
        le=50,
        description="Maximum number of results"
    ),
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Search categories by name.

    Performs a case-insensitive search across both system and user categories.

    ### Features:
    - Searches in category names
    - Includes both system and user's custom categories
    - Results are limited to prevent performance issues
    - Case-insensitive matching

    ### Parameters:
    - **q**: Search term (minimum 1 character)
    - **limit**: Maximum results (1-50, default 10)

    ### Access Control:
    - Requires authentication
    - Returns system categories + user's own categories

    ### Use Cases:
    - Autocomplete in category selection
    - Quick category lookup
    - Category discovery
    """
    categories = await category_crud.search_categories(
        db=db, search_term=q, user_id=current_user.id, limit=limit
    )

    return [CategoryResponse.model_validate(cat) for cat in categories]


# ============================================
# GET CATEGORY
# ============================================

@router.get(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Get category",
    description="Get a specific category by ID",
    response_description="The requested category",
    responses={
        200: {"description": "Category found"},
        401: {"description": "Not authenticated"},
        404: {"description": "Category not found"},
    },
)
async def get_category(
    category_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific category by ID.

    Retrieves detailed information about a category.

    ### Access Control:
    - Returns category if it's a system category (available to all)
    - Returns category if it belongs to the current user
    - Returns 404 if category doesn't exist or user doesn't have access

    ### Use Cases:
    - View category details before creating expense
    - Display category information in UI
    - Verify category accessibility

    ### Errors:
    - **401**: Not authenticated
    - **404**: Category not found or not accessible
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
    summary="Create category",
    description="Create a new custom category for the current user",
    response_description="The created category",
)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new custom category.

    Allows users to create personalized expense categories beyond the
    system-defined ones.

    ### Validation Rules:
    - **Name**: 1-100 characters, must be unique for the user
    - **Color**: Valid hex color code (e.g., #FF5733)
    - **Icon**: Optional, max 50 characters

    ### Business Rules:
    - Category names must be unique per user
    - Cannot create system categories through this endpoint
    - Color and icon help with visual organization in the UI

    ### Errors:
    - **400**: Category with this name already exists
    - **401**: Not authenticated
    - **422**: Invalid input data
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

@router.put(
    "/{category_id}",
    response_model=CategoryResponse,
    summary="Update category",
    description="Update a custom category owned by the current user",
    response_description="The updated category",
)
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update a custom category.

    Allows modification of category properties including name, color, and icon.

    ### Access Control:
    - Only the category owner can update it
    - System categories cannot be modified
    - Returns 404 if category doesn't exist or isn't owned by user

    ### Updatable Fields:
    - **Name**: 1-100 characters, must be unique for the user
    - **Color**: Valid hex color code
    - **Icon**: Optional icon identifier

    ### Errors:
    - **400**: New name conflicts with existing category
    - **401**: Not authenticated
    - **404**: Category not found or not owned by user
    - **422**: Invalid input data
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

    # Verify ownership (return 404 instead of 403 to not reveal
    # category exists)
    if category.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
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

@router.delete(
    "/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete category",
    description="Delete a custom category owned by the current user",
    responses={
        204: {"description": "Category deleted successfully"},
        400: {"description": "Category has associated expenses"},
        401: {"description": "Not authenticated"},
        404: {"description": "Category not found"},
    },
)
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a custom category.

    Permanently removes a user-created category from the system.

    ### Access Control:
    - Only the category owner can delete it
    - System categories cannot be deleted
    - Returns 404 if category doesn't exist or isn't owned by user

    ### Business Rules:
    - Cannot delete categories with associated expenses
    - Must reassign or delete expenses before deleting category
    - Deletion is permanent and cannot be undone

    ### Errors:
    - **400**: Category has associated expenses
    - **401**: Not authenticated
    - **404**: Category not found or not owned by user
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

    # Verify ownership (return 404 instead of 403 to not reveal
    # category exists)
    if category.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found",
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
# HELPER FUNCTIONS
# ============================================

async def invalidate_system_categories_cache():
    """
    Invalidate the system categories cache

    This should be called when system categories are modified
    (though system categories typically don't change after initial setup)
    """
    cache_key = make_cache_key("categories", "system")
    await redis_client.delete(cache_key)
