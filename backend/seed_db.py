#!/usr/bin/env python3
"""
Database seeding script
Run this to populate the database with initial data
"""

import asyncio
import sys
from pathlib import Path

# Add app to path
sys.path.insert(0, str(Path(__file__).parent))

from app.seeds.categories import seed_categories, delete_all_system_categories


async def seed_all():
    """
    Run all seed scripts
    """
    print("\n" + "=" * 60)
    print("EXPENSE TRACKER - DATABASE SEEDING")
    print("=" * 60 + "\n")
    
    # Seed categories
    await seed_categories()
    
    print("\n" + "=" * 60)
    print("✅ SEEDING COMPLETED")
    print("=" * 60 + "\n")


async def reset_seeds():
    """
    Reset/delete all seeded data
    WARNING: This will delete all system categories!
    """
    print("\n" + "=" * 60)
    print("⚠️  RESETTING SEED DATA")
    print("=" * 60 + "\n")
    
    response = input("Are you sure you want to delete all seed data? (yes/no): ")
    if response.lower() != "yes":
        print("Aborted.")
        return
    
    await delete_all_system_categories()
    
    print("\n" + "=" * 60)
    print("✅ SEED DATA RESET COMPLETED")
    print("=" * 60 + "\n")


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Database seeding utility")
    parser.add_argument(
        "action",
        choices=["seed", "reset"],
        help="Action to perform: 'seed' to populate data, 'reset' to delete seed data"
    )
    
    args = parser.parse_args()
    
    if args.action == "seed":
        asyncio.run(seed_all())
    elif args.action == "reset":
        asyncio.run(reset_seeds())


if __name__ == "__main__":
    main()

