#!/bin/bash

echo "========================================="
echo "User Management API - Setup Script"
echo "========================================="
echo ""

# Check if .env file exists
if [ -f .env ]; then
    echo "✓ .env file already exists"
else
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "✓ .env file created"
    echo ""
    echo "⚠️  IMPORTANT: Please update the following in your .env file:"
    echo "   - SECRET_KEY (generate a secure random key)"
    echo "   - SMTP_* variables (for email functionality)"
    echo ""
fi

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "✓ Virtual environment already exists"
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt
echo "✓ Dependencies installed"

echo ""
echo "========================================="
echo "Setup complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Update .env file with your configuration"
echo "2. Start PostgreSQL and Redis services"
echo "3. Run migrations: alembic upgrade head"
echo "4. Start the application: uvicorn app.main:app --reload"
echo ""
echo "Or use Docker Compose:"
echo "  docker-compose up -d"
echo ""
echo "API Documentation: http://localhost:8000/api/docs"
echo ""
