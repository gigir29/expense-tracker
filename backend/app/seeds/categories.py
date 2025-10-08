"""
Seed script for system categories
Inserts predefined categories into the database
"""

import asyncio
import logging
from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.models.category import Category, SYSTEM_CATEGORIES

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def seed_categories():
    """
    Seed system categories into the database
    Skips categories that already exist
    """
    async with AsyncSessionLocal() as session:
        try:
            logger.info("Starting category seed...")
            
            # Check existing categories
            result = await session.execute(
                select(Category).where(Category.is_system == True)
            )
            existing_categories = result.scalars().all()
            existing_names = {cat.name for cat in existing_categories}
            
            logger.info(f"Found {len(existing_categories)} existing system categories")
            
            # Insert new categories
            categories_to_add = []
            for cat_data in SYSTEM_CATEGORIES:
                if cat_data["name"] not in existing_names:
                    category = Category(
                        name=cat_data["name"],
                        color=cat_data["color"],
                        icon=cat_data["icon"],
                        is_system=True,
                        user_id=None  # System categories have no owner
                    )
                    categories_to_add.append(category)
                    logger.info(f"Adding category: {cat_data['name']}")
                else:
                    logger.info(f"Skipping existing category: {cat_data['name']}")
            
            if categories_to_add:
                session.add_all(categories_to_add)
                await session.commit()
                logger.info(f"✅ Successfully seeded {len(categories_to_add)} categories")
            else:
                logger.info("✅ All system categories already exist, nothing to seed")
            
            # Display all system categories
            result = await session.execute(
                select(Category).where(Category.is_system == True).order_by(Category.id)
            )
            all_categories = result.scalars().all()
            
            logger.info("\n" + "=" * 60)
            logger.info("SYSTEM CATEGORIES")
            logger.info("=" * 60)
            for cat in all_categories:
                logger.info(f"ID: {cat.id:2d} | {cat.name:25s} | {cat.color} | {cat.icon}")
            logger.info("=" * 60 + "\n")
            
        except Exception as e:
            logger.error(f"❌ Error seeding categories: {e}")
            await session.rollback()
            raise


async def delete_all_system_categories():
    """
    Delete all system categories (for testing/reset purposes)
    WARNING: Use with caution!
    """
    async with AsyncSessionLocal() as session:
        try:
            logger.warning("Deleting all system categories...")
            
            result = await session.execute(
                select(Category).where(Category.is_system == True)
            )
            categories = result.scalars().all()
            
            for cat in categories:
                await session.delete(cat)
            
            await session.commit()
            logger.info(f"✅ Deleted {len(categories)} system categories")
            
        except Exception as e:
            logger.error(f"❌ Error deleting categories: {e}")
            await session.rollback()
            raise


def main():
    """Main entry point for seeding"""
    asyncio.run(seed_categories())


if __name__ == "__main__":
    main()

