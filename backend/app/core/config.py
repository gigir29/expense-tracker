"""
Configuration module using Pydantic Settings
Loads configuration from environment variables
"""

import secrets
from typing import List, Optional

from pydantic import EmailStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # ============================================
    # APPLICATION
    # ============================================
    APP_NAME: str = "Expense Tracker"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ============================================
    # API
    # ============================================
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_PREFIX: str = "/api"

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | List[str]) -> List[str] | str:
        """Parse CORS origins from string or list"""
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # ============================================
    # DATABASE (PostgreSQL)
    # ============================================
    DATABASE_URL: str = (
        "postgresql+asyncpg://expense_user:expense_password@localhost:5432/expense_tracker"
    )
    DATABASE_ECHO: bool = False

    # Individual PostgreSQL settings (for Docker Compose)
    POSTGRES_USER: str = "expense_user"
    POSTGRES_PASSWORD: str = "expense_password"
    POSTGRES_DB: str = "expense_tracker"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432

    @property
    def database_url_sync(self) -> str:
        """Get synchronous database URL (for Alembic)"""
        return self.DATABASE_URL.replace("+asyncpg", "").replace("+aiosqlite", "")

    # ============================================
    # SECURITY & AUTHENTICATION
    # ============================================
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"

    # JWT Token Settings
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Password Hashing
    BCRYPT_ROUNDS: int = 12

    # ============================================
    # EMAIL (SMTP)
    # ============================================
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM: Optional[EmailStr] = None
    SMTP_FROM_NAME: str = "Expense Tracker"
    SMTP_TLS: bool = True
    SMTP_SSL: bool = False

    # Email Token Settings
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24
    PASSWORD_RESET_EXPIRE_HOURS: int = 1

    # Frontend URL for email links
    FRONTEND_URL: str = "http://localhost:3000"

    # Development settings
    SKIP_EMAIL_VERIFICATION_IN_DEV: bool = True

    @property
    def smtp_configured(self) -> bool:
        """Check if SMTP is configured"""
        return bool(self.SMTP_USER and self.SMTP_PASSWORD and self.SMTP_FROM)

    @property
    def should_skip_email_verification(self) -> bool:
        """Check if email verification should be skipped in development"""
        return self.SKIP_EMAIL_VERIFICATION_IN_DEV and self.is_development

    # ============================================
    # REDIS (Cache & Rate Limiting)
    # ============================================
    REDIS_ENABLED: bool = True
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    REDIS_MAX_CONNECTIONS: int = 10

    # Cache Settings
    CACHE_EXPIRE_SECONDS: int = 3600

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60  # seconds

    @property
    def REDIS_URL(self) -> str:
        """Build Redis connection URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # ============================================
    # FILE UPLOADS & STORAGE
    # ============================================
    MAX_UPLOAD_SIZE_MB: int = 5
    ALLOWED_EXTENSIONS: List[str] = ["pdf", "csv"]

    @field_validator("ALLOWED_EXTENSIONS", mode="before")
    @classmethod
    def parse_extensions(cls, v: str | List[str]) -> List[str]:
        """Parse allowed extensions from string or list"""
        if isinstance(v, str):
            return [i.strip() for i in v.strip("[]").replace('"', "").split(",")]
        return v

    # ============================================
    # LOGGING
    # ============================================
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    LOG_FORMAT: str = "json"  # json or text

    # ============================================
    # TESTING
    # ============================================
    TEST_DATABASE_URL: str = "sqlite+aiosqlite:///./test.db"
    TEST_EMAIL_BACKEND: str = "console"

    # ============================================
    # PAGINATION & LIMITS
    # ============================================
    DEFAULT_PAGE_SIZE: int = 50
    MAX_PAGE_SIZE: int = 100

    # Export limits
    MAX_EXPORT_RECORDS: int = 10000
    EXPORT_TIMEOUT_SECONDS: int = 30

    # ============================================
    # TIMEZONE & LOCALIZATION
    # ============================================
    DEFAULT_TIMEZONE: str = "UTC"
    DEFAULT_CURRENCY: str = "USD"

    # ============================================
    # DOCKER
    # ============================================
    COMPOSE_PROJECT_NAME: str = "expense-tracker"

    # ============================================
    # MONITORING (Optional)
    # ============================================
    SENTRY_DSN: Optional[str] = None
    SENTRY_ENABLED: bool = False

    # ============================================
    # AWS S3 (Optional)
    # ============================================
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    AWS_S3_BUCKET: Optional[str] = None

    @property
    def is_production(self) -> bool:
        """Check if running in production"""
        return self.ENVIRONMENT.lower() == "production"

    @property
    def is_development(self) -> bool:
        """Check if running in development"""
        return self.ENVIRONMENT.lower() == "development"

    @property
    def is_testing(self) -> bool:
        """Check if running tests"""
        return self.ENVIRONMENT.lower() == "testing"

    def get_database_url(self) -> str:
        """Get database URL based on environment"""
        if self.is_testing:
            return self.TEST_DATABASE_URL
        return self.DATABASE_URL


# Create global settings instance
settings = Settings()


# ============================================
# UTILITY FUNCTIONS
# ============================================


def get_settings() -> Settings:
    """
    Dependency function to get settings
    Useful for FastAPI dependency injection
    """
    return settings


def print_settings():
    """Print current settings (for debugging)"""
    print("\n" + "=" * 50)
    print("EXPENSE TRACKER - CONFIGURATION")
    print("=" * 50)
    print(f"App Name: {settings.APP_NAME}")
    print(f"Version: {settings.APP_VERSION}")
    print(f"Environment: {settings.ENVIRONMENT}")
    print(f"Debug: {settings.DEBUG}")
    print(f"API Host: {settings.API_HOST}:{settings.API_PORT}")
    print(
        f"Database: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
    print(f"Redis: {settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}")
    print(f"SMTP Configured: {settings.smtp_configured}")
    print(f"Frontend URL: {settings.FRONTEND_URL}")
    print(f"CORS Origins: {', '.join(settings.BACKEND_CORS_ORIGINS)}")
    print("=" * 50 + "\n")


if __name__ == "__main__":
    # Test configuration
    print_settings()
