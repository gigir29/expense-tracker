#!/usr/bin/env python3
"""
Script to create database and tables for development
"""

import asyncio
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "backend"))

from sqlalchemy.ext.asyncio import create_async_engine
from app.core.database import Base
from app.core.config import settings
from app.models import user, category, expense, email_verification_token, password_reset_token


async def create_database():
    """Create database and all tables"""
    print("🔧 Creating database...")

    # Create async engine
    engine = create_async_engine(settings.get_database_url())

    try:
        # Create all tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Database created successfully!")

        # Verify tables were created
        async with engine.begin() as conn:
            from sqlalchemy import text

            result = await conn.execute(text("SELECT name FROM sqlite_master WHERE type='table';"))
            tables = result.fetchall()
            print(f"📋 Created tables: {[table[0] for table in tables]}")

    except Exception as e:
        print(f"❌ Error creating database: {e}")
        return False
    finally:
        await engine.dispose()

    return True


if __name__ == "__main__":
    success = asyncio.run(create_database())
    if success:
        print("🎉 Database setup complete!")
    else:
        print("💥 Database setup failed!")
        sys.exit(1)
