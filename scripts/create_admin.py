#!/usr/bin/env python3
"""Script to create an admin user."""

import asyncio
import sys
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
sys.path.insert(0, '.')

from app.core.config import settings
from app.core.security import get_password_hash
from app.db.models.user import User, UserRole
from app.db.base import Base


async def create_admin():
    """Create an admin user."""
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    # Create tables if they don't exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    async with async_session() as session:
        # Check if admin already exists
        from sqlalchemy import select
        result = await session.execute(
            select(User).where(User.email == "admin@example.com")
        )
        existing_admin = result.scalar_one_or_none()
        
        if existing_admin:
            print("❌ Admin user already exists!")
            return
        
        # Create admin user
        admin = User(
            email="admin@example.com",
            name="Admin User",
            password_hash=get_password_hash("Admin@123"),
            role=UserRole.ADMIN,
            email_verified=True,
            is_active=True
        )
        
        session.add(admin)
        await session.commit()
        
        print("✓ Admin user created successfully!")
        print("")
        print("Email: admin@example.com")
        print("Password: Admin@123")
        print("")
        print("⚠️  Please change this password after first login!")
    
    await engine.dispose()


if __name__ == "__main__":
    print("Creating admin user...")
    asyncio.run(create_admin())
