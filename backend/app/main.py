"""
Expense Tracker API - Main Application
FastAPI application setup with middleware, CORS, and API routes
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
import logging

# Core configuration
from app.core.config import settings
from app.core.database import check_db_connection, close_db

# This will be uncommented later as we create the modules
# from app.api.endpoints import auth, expenses, categories, reports, exports

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    # Startup
    logger.info("🚀 Starting Expense Tracker API...")

    # Check database connection
    db_ok = await check_db_connection()
    if not db_ok:
        logger.warning("⚠️ Database connection failed, but continuing...")

    # Initialize database tables (will be uncommented later when we have models)
    # from app.core.database import init_db
    # await init_db()

    logger.info("✅ Application started successfully")

    yield

    # Shutdown
    logger.info("🛑 Shutting down Expense Tracker API...")
    await close_db()
    logger.info("✅ Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description="API para gestión y análisis de gastos personales",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    debug=settings.DEBUG,
)


# ============================================
# MIDDLEWARE CONFIGURATION
# ============================================

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware (security)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", "*.localhost"],
)


# ============================================
# EXCEPTION HANDLERS
# ============================================


@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404, content={"detail": "Resource not found", "path": str(request.url.path)}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors"""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "message": "An unexpected error occurred"},
    )


# ============================================
# ROOT ROUTES
# ============================================


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint - API information
    """
    return {
        "message": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/api/health", tags=["Health"])
async def api_health_check():
    """
    API Health check endpoint
    """
    return {
        "status": "healthy",
        "api_version": settings.APP_VERSION,
        "message": "API is running",
    }


# ============================================
# API ROUTES
# ============================================
# Routes will be added as we create the endpoint modules

# TODO: Uncomment these as we create the routers
# app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
# app.include_router(expenses.router, prefix="/api/expenses", tags=["Expenses"])
# app.include_router(categories.router, prefix="/api/categories", tags=["Categories"])
# app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])
# app.include_router(exports.router, prefix="/api/exports", tags=["Exports"])


# ============================================
# MAIN ENTRY POINT
# ============================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
