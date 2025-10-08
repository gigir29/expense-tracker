"""
Main API router that includes all endpoint routers
"""

from fastapi import APIRouter

from app.api.endpoints import auth, categories, expenses, reports


# Create main API router
api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router)
api_router.include_router(categories.router)
api_router.include_router(expenses.router)
api_router.include_router(reports.router)

# Future routers will be added here:
# api_router.include_router(users.router)
