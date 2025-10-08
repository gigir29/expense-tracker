"""
API tests for category endpoints
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.category import Category


# ============================================
# LIST CATEGORIES TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_empty(authenticated_client: AsyncClient):
    """
    Test listing categories when none exist

    - Should return empty list
    """
    response = await authenticated_client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    assert "categories" in data
    assert data["categories"] == []
    assert data["total"] == 0


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_with_system_categories(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test listing categories with system categories

    - Should return system categories
    """
    # Create system categories
    for i in range(3):
        cat = Category(
            name=f"System Category {i}",
            color=f"#FF000{i}",
            is_system=True,
        )
        db_session.add(cat)
    await db_session.commit()

    response = await authenticated_client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 3
    assert data["total"] == 3


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_with_user_categories(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test listing categories with user categories

    - Should return user's custom categories
    """
    # Create user categories
    for i in range(2):
        cat = Category(
            name=f"User Category {i}",
            color=f"#00FF0{i}",
            user_id=test_user.id,
            is_system=False,
        )
        db_session.add(cat)
    await db_session.commit()

    response = await authenticated_client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 2
    assert data["total"] == 2


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_mixed(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test listing categories with both system and user categories

    - Should return both types
    """
    # Create system category
    cat1 = Category(name="Food", color="#FF0000", is_system=True)
    db_session.add(cat1)

    # Create user category
    cat2 = Category(
        name="Custom",
        color="#00FF00",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat2)

    await db_session.commit()

    response = await authenticated_client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 2
    assert data["total"] == 2


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_exclude_other_users(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
    other_user: User,
):
    """
    Test that listing excludes other users' categories

    - Should only show current user's custom categories
    - Should show all system categories
    """  # noqa: E501
    # Create system category
    cat1 = Category(name="Food", color="#FF0000", is_system=True)
    db_session.add(cat1)

    # Create test_user category
    cat2 = Category(
        name="My Category",
        color="#00FF00",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat2)

    # Create other_user category
    cat3 = Category(
        name="Other Category",
        color="#0000FF",
        user_id=other_user.id,
        is_system=False,
    )
    db_session.add(cat3)

    await db_session.commit()

    response = await authenticated_client.get("/api/categories")

    assert response.status_code == 200
    data = response.json()
    # Should only see system category + own category (not other user's)
    assert len(data["categories"]) == 2


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_pagination(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test category listing with pagination

    - Should respect page and page_size parameters
    """
    # Create 15 system categories
    for i in range(15):
        cat = Category(name=f"Category {i}", color="#FF0000", is_system=True)
        db_session.add(cat)
    await db_session.commit()

    # Get first page
    response = await authenticated_client.get("/api/categories?page=1&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 10
    assert data["total"] == 15
    assert data["page"] == 1

    # Get second page
    response = await authenticated_client.get("/api/categories?page=2&page_size=10")
    assert response.status_code == 200
    data = response.json()
    assert len(data["categories"]) == 5
    assert data["total"] == 15
    assert data["page"] == 2


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_list_categories_unauthenticated(
    client: AsyncClient,
):
    """
    Test listing categories without authentication

    - Should return 401 status
    """
    response = await client.get("/api/categories")

    assert response.status_code == 401


# ============================================
# CREATE CATEGORY TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test successful category creation

    - Should create user category
    - Should return 201 status
    """
    category_data = {
        "name": "My Custom Category",
        "color": "#FF5733",
        "icon": "🎯",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == category_data["name"]
    assert data["color"] == category_data["color"]
    assert data["icon"] == category_data["icon"]
    assert data["is_system"] is False
    assert "id" in data


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_minimal_data(
    authenticated_client: AsyncClient,
):
    """
    Test category creation with minimal data

    - Icon should be optional
    """
    category_data = {
        "name": "Minimal Category",
        "color": "#FF5733",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code == 201
    data = response.json()
    assert data["name"] == category_data["name"]
    assert data["color"] == category_data["color"]


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_missing_required_fields(
    authenticated_client: AsyncClient,
):
    """
    Test category creation with missing required fields

    - Should return 422 validation error
    """
    # Missing name
    response = await authenticated_client.post(
        "/api/categories",
        json={"color": "#FF5733"},
    )
    assert response.status_code == 422

    # Missing color
    response = await authenticated_client.post(
        "/api/categories",
        json={"name": "Test Category"},
    )
    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_invalid_color_format(
    authenticated_client: AsyncClient,
):
    """
    Test category creation with invalid color format

    - Should return 422 validation error
    """
    invalid_colors = [
        "FF5733",  # Missing #
        "#GG5733",  # Invalid hex
        "#FF57",  # Too short
        "red",  # Color name
        "#FF57331",  # Too long
    ]

    for color in invalid_colors:
        category_data = {
            "name": "Test Category",
            "color": color,
        }
        response = await authenticated_client.post("/api/categories", json=category_data)
        assert response.status_code == 422, f"Failed for color: {color}"


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_duplicate_name_same_user(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test creating category with duplicate name for same user

    - Should return 400 error
    """
    # Create first category
    cat = Category(
        name="Duplicate Name",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()

    # Try to create second with same name
    category_data = {
        "name": "Duplicate Name",
        "color": "#00FF00",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code == 400


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_duplicate_name_different_user(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test creating category with same name as another user

    - Should succeed (names are per-user)
    """
    # Create category for other user
    cat = Category(
        name="Shared Name",
        color="#FF0000",
        user_id=other_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()

    # Create category for current user with same name
    category_data = {
        "name": "Shared Name",
        "color": "#00FF00",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code == 201


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_empty_name(
    authenticated_client: AsyncClient,
):
    """
    Test category creation with empty name

    - Should return 422 validation error
    """
    category_data = {
        "name": "",
        "color": "#FF5733",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_very_long_name(
    authenticated_client: AsyncClient,
):
    """
    Test category creation with very long name

    - Should either accept (within limits) or reject
    """
    category_data = {
        "name": "A" * 200,  # Very long name
        "color": "#FF5733",
    }

    response = await authenticated_client.post("/api/categories", json=category_data)

    assert response.status_code in [201, 422]


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_create_category_unauthenticated(
    client: AsyncClient,
):
    """
    Test category creation without authentication

    - Should return 401 status
    """
    category_data = {
        "name": "Test Category",
        "color": "#FF5733",
    }

    response = await client.post("/api/categories", json=category_data)

    assert response.status_code == 401


# ============================================
# GET CATEGORY TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_get_category_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test getting specific category

    - Should return category details
    """
    cat = Category(
        name="Test Category",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.get(f"/api/categories/{cat.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == cat.id
    assert data["name"] == cat.name
    assert data["color"] == cat.color


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_get_system_category(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test getting system category

    - Should be accessible to all users
    """
    cat = Category(name="Food", color="#FF0000", is_system=True)
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.get(f"/api/categories/{cat.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["is_system"] is True


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_get_category_nonexistent(authenticated_client: AsyncClient):
    """
    Test getting non-existent category

    - Should return 404 status
    """
    response = await authenticated_client.get("/api/categories/99999")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_get_category_another_user(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test getting another user's category

    - Should return 404 (not accessible)
    """
    cat = Category(
        name="Other User Category",
        color="#FF0000",
        user_id=other_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.get(f"/api/categories/{cat.id}")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_get_category_unauthenticated(
    client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test getting category without authentication

    - Should return 401 status
    """
    cat = Category(name="Test", color="#FF0000", is_system=True)
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await client.get(f"/api/categories/{cat.id}")

    assert response.status_code == 401


# ============================================
# UPDATE CATEGORY TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test successful category update

    - Should update category
    - Should return updated data
    """
    cat = Category(
        name="Original Name",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {
        "name": "Updated Name",
        "color": "#00FF00",
    }

    response = await authenticated_client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["color"] == "#00FF00"


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_partial(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test partial category update

    - Should update only specified fields
    """
    cat = Category(
        name="Original",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {"name": "Updated"}

    response = await authenticated_client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated"
    assert data["color"] == "#FF0000"  # Unchanged


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_system_category(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test updating system category

    - Should return 403 (system categories can't be updated)
    """
    cat = Category(name="Food", color="#FF0000", is_system=True)
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {"name": "Updated Food"}

    response = await authenticated_client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 403


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_nonexistent(authenticated_client: AsyncClient):
    """
    Test updating non-existent category

    - Should return 404 status
    """
    update_data = {"name": "Updated"}

    response = await authenticated_client.put("/api/categories/99999", json=update_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_another_user(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test updating another user's category

    - Should return 404 (not accessible)
    """
    cat = Category(
        name="Other Category",
        color="#FF0000",
        user_id=other_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {"name": "Hacked"}

    response = await authenticated_client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_invalid_color(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating category with invalid color

    - Should return 422 validation error
    """
    cat = Category(
        name="Test",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {"color": "invalid"}

    response = await authenticated_client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_update_category_unauthenticated(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test updating category without authentication

    - Should return 401 status
    """
    cat = Category(
        name="Test",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    update_data = {"name": "Updated"}

    response = await client.put(f"/api/categories/{cat.id}", json=update_data)

    assert response.status_code == 401


# ============================================
# DELETE CATEGORY TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_delete_category_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test successful category deletion

    - Should delete category
    - Should return 204 status
    """
    cat = Category(
        name="Delete Me",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.delete(f"/api/categories/{cat.id}")

    assert response.status_code == 204


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_delete_category_system_category(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test deleting system category

    - Should return 403 (system categories can't be deleted)
    """
    cat = Category(name="Food", color="#FF0000", is_system=True)
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.delete(f"/api/categories/{cat.id}")

    assert response.status_code == 403


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_delete_category_nonexistent(authenticated_client: AsyncClient):
    """
    Test deleting non-existent category

    - Should return 404 status
    """
    response = await authenticated_client.delete("/api/categories/99999")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_delete_category_another_user(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    other_user: User,
):
    """
    Test deleting another user's category

    - Should return 404 (not accessible)
    """
    cat = Category(
        name="Other Category",
        color="#FF0000",
        user_id=other_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await authenticated_client.delete(f"/api/categories/{cat.id}")

    assert response.status_code == 404


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_delete_category_unauthenticated(
    client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test deleting category without authentication

    - Should return 401 status
    """
    cat = Category(
        name="Test",
        color="#FF0000",
        user_id=test_user.id,
        is_system=False,
    )
    db_session.add(cat)
    await db_session.commit()
    await db_session.refresh(cat)

    response = await client.delete(f"/api/categories/{cat.id}")

    assert response.status_code == 401


# ============================================
# SEARCH CATEGORIES TESTS
# ============================================


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_search_categories_success(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
    test_user: User,
):
    """
    Test searching categories

    - Should return matching categories
    """
    # Create categories
    cat1 = Category(name="Food Shopping", color="#FF0000", is_system=True)
    cat2 = Category(
        name="Shopping Mall",
        color="#00FF00",
        user_id=test_user.id,
        is_system=False,
    )
    cat3 = Category(name="Transport", color="#0000FF", is_system=True)
    db_session.add_all([cat1, cat2, cat3])
    await db_session.commit()

    # Search for "Shopping"
    response = await authenticated_client.get("/api/categories/search?q=Shopping")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    names = [cat["name"] for cat in data]
    assert "Food Shopping" in names
    assert "Shopping Mall" in names
    assert "Transport" not in names


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_search_categories_case_insensitive(
    authenticated_client: AsyncClient,
    db_session: AsyncSession,
):
    """
    Test that search is case-insensitive

    - Should match regardless of case
    """
    cat = Category(name="Food Shopping", color="#FF0000", is_system=True)
    db_session.add(cat)
    await db_session.commit()

    # Search with lowercase
    response = await authenticated_client.get("/api/categories/search?q=food")

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Food Shopping"


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_search_categories_no_results(authenticated_client: AsyncClient):
    """
    Test searching with no matching results

    - Should return empty list
    """
    response = await authenticated_client.get("/api/categories/search?q=NonexistentCategory")

    assert response.status_code == 200
    data = response.json()
    assert data == []


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_search_categories_missing_query(
    authenticated_client: AsyncClient,
):
    """
    Test search without query parameter

    - Should return 422 validation error
    """
    response = await authenticated_client.get("/api/categories/search")

    assert response.status_code == 422


@pytest.mark.api
@pytest.mark.category
@pytest.mark.asyncio
async def test_search_categories_unauthenticated(client: AsyncClient):
    """
    Test searching categories without authentication

    - Should return 401 status
    """
    response = await client.get("/api/categories/search?q=Food")

    assert response.status_code == 401
