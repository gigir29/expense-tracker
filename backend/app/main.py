"""
Expense Tracker API - Main Application
FastAPI application setup with middleware, CORS, and API routes
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

# API router
from app.api.router import api_router

# Core configuration
from app.core.config import settings
from app.core.database import check_db_connection, close_db
from app.core.redis import redis_client

# Middleware
from app.middleware import RateLimitMiddleware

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

    # Connect to Redis
    await redis_client.connect()

    logger.info("✅ Application started successfully")

    yield

    # Shutdown
    logger.info("🛑 Shutting down Expense Tracker API...")
    await close_db()
    await redis_client.disconnect()
    logger.info("✅ Shutdown complete")


# API metadata and documentation
description = """
## Expense Tracker API 🚀

API para gestión y análisis de gastos personales con autenticación,
categorización, reportes y exportación de datos.

### Características principales:

* **Autenticación** - Registro, login, verificación de email,
  recuperación de contraseña
* **Gestión de Gastos** - CRUD completo con soft-delete y filtros
  avanzados
* **Categorías** - Sistema de categorías predefinidas y personalizadas
* **Reportes** - Análisis mensuales, estadísticas y comparativas
* **Exportación** - Generación de reportes en CSV y PDF
* **Rate Limiting** - Control de tasa de peticiones con Redis
* **Caché** - Optimización de consultas frecuentes

### Autenticación:

La API utiliza JWT (JSON Web Tokens) para autenticación.
Para acceder a endpoints protegidos:

1. Registra un usuario en `/api/auth/register`
2. Verifica el email con el token recibido
3. Inicia sesión en `/api/auth/login` para obtener tokens
4. Incluye el access token en el header: `Authorization: Bearer {token}`
"""

tags_metadata = [
    {
        "name": "Authentication",
        "description": (
            "Endpoints para registro, login, verificación de email "
            "y gestión de contraseñas."
        ),
    },
    {
        "name": "Categories",
        "description": (
            "Gestión de categorías de gastos. Incluye categorías "
            "del sistema y personalizadas."
        ),
    },
    {
        "name": "Expenses",
        "description": (
            "CRUD completo de gastos con filtros, soft-delete "
            "y resumen de estadísticas."
        ),
    },
    {
        "name": "Reports",
        "description": (
            "Reportes y análisis de gastos: mensuales, por categoría, "
            "estadísticas y comparativas."
        ),
    },
    {
        "name": "Exports",
        "description": (
            "Exportación de datos en formatos CSV y PDF " "con filtros configurables."
        ),
    },
    {
        "name": "Health",
        "description": (
            "Endpoints para verificar el estado de la API " "y sus dependencias."
        ),
    },
]

# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    description=description,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=tags_metadata,
    lifespan=lifespan,
    debug=settings.DEBUG,
    contact={
        "name": "Expense Tracker API",
        "url": "https://github.com/yourusername/expense-tracker",
        "email": "support@expensetracker.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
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
# Disabled in testing to allow test hosts
if not settings.is_testing:
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1", "*.localhost"],
    )

# Rate Limiting Middleware
if settings.RATE_LIMIT_ENABLED:
    app.add_middleware(RateLimitMiddleware)
    logger.info("✅ Rate limiting middleware enabled")


# ============================================
# EXCEPTION HANDLERS
# ============================================


@app.exception_handler(404)
async def not_found_handler(request, exc):  # noqa: ARG001
    """Handle 404 errors"""
    return JSONResponse(
        status_code=404,
        content={"detail": "Resource not found", "path": str(request.url.path)},
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):  # noqa: ARG001
    """Handle 500 errors"""
    logger.error("Internal server error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": "An unexpected error occurred",
        },
    )


# ============================================
# ROOT ROUTES
# ============================================


@app.get(
    "/",
    tags=["Health"],
    summary="Root endpoint",
    response_description="API information and documentation links",
)
async def root():
    """
    Root endpoint - API information

    Returns basic information about the API including:
    - Application name and version
    - Current environment
    - Links to documentation
    """
    return {
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
    }


@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    response_description="Health status of the API",
)
async def health_check():
    """
    Health check endpoint for monitoring

    Returns the current health status of the API.
    Can be used by load balancers and monitoring tools.
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "timestamp": __import__("datetime").datetime.now().isoformat(),
    }


@app.get(
    "/api/health",
    tags=["Health"],
    summary="API health check",
    response_description="Health status of the API endpoints",
)
async def api_health_check():
    """
    API Health check endpoint

    Verifies that the API endpoints are accessible and functioning.
    """
    return {
        "status": "healthy",
        "api_version": settings.APP_VERSION,
        "message": "API is running",
        "timestamp": __import__("datetime").datetime.now().isoformat(),
    }


# ============================================
# API ROUTES
# ============================================

# Include all API routes
app.include_router(api_router, prefix="/api")

# Future routers will be added to app/api/router.py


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
