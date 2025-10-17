#!/usr/bin/env python3
"""Verify project setup and structure."""

import os
import sys
from pathlib import Path


def check_file_exists(filepath: str) -> bool:
    """Check if a file exists."""
    exists = Path(filepath).exists()
    status = "✓" if exists else "✗"
    print(f"{status} {filepath}")
    return exists


def main():
    """Main verification function."""
    print("Verifying User Management API Setup...\n")
    
    required_files = [
        # Core application files
        "app/__init__.py",
        "app/main.py",
        
        # API routes
        "app/api/__init__.py",
        "app/api/deps.py",
        "app/api/routes/v1/__init__.py",
        "app/api/routes/v1/auth.py",
        "app/api/routes/v1/users.py",
        "app/api/routes/v1/profile.py",
        "app/api/routes/v1/health.py",
        
        # Core modules
        "app/core/__init__.py",
        "app/core/config.py",
        "app/core/security.py",
        
        # Database
        "app/db/__init__.py",
        "app/db/base.py",
        "app/db/session.py",
        "app/db/models/__init__.py",
        "app/db/models/user.py",
        
        # Schemas
        "app/schemas/__init__.py",
        "app/schemas/common.py",
        "app/schemas/user.py",
        "app/schemas/auth.py",
        
        # Services
        "app/services/__init__.py",
        "app/services/auth_service.py",
        "app/services/user_service.py",
        
        # Utils
        "app/utils/__init__.py",
        "app/utils/dependencies.py",
        
        # Tests
        "tests/__init__.py",
        "tests/conftest.py",
        "tests/test_auth.py",
        "tests/test_users.py",
        "tests/test_profile.py",
        "tests/test_health.py",
        
        # Alembic
        "alembic.ini",
        "alembic/env.py",
        "alembic/script.py.mako",
        
        # Configuration
        "requirements.txt",
        ".env.example",
        ".gitignore",
        "pytest.ini",
        
        # Docker
        "Dockerfile",
        "docker-compose.yml",
        ".dockerignore",
        
        # Documentation
        "README.md",
        "ARCHITECTURE.md",
        "DEPLOYMENT.md",
        "CONTRIBUTING.md",
        "QUICKSTART.md",
        "Makefile",
    ]
    
    print("Checking required files:\n")
    all_exist = all(check_file_exists(f) for f in required_files)
    
    print("\n" + "="*50)
    if all_exist:
        print("✓ All required files are present!")
        print("\nNext steps:")
        print("1. Copy .env.example to .env and configure")
        print("2. Run: docker-compose up -d")
        print("3. Visit: http://localhost:8000/docs")
        print("\nOr see QUICKSTART.md for detailed instructions")
        return 0
    else:
        print("✗ Some required files are missing!")
        print("Please ensure all files are properly created.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
