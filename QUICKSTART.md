# Quick Start Guide

Get the User Management API up and running in 5 minutes!

## 🚀 Quick Start with Docker (Recommended)

### 1. Prerequisites
- Docker Desktop installed
- Git

### 2. Clone and Start

```bash
# Clone repository
git clone <repository-url>
cd user-management-api

# Start all services
docker-compose up -d

# Check if services are running
docker-compose ps

# View logs
docker-compose logs -f api
```

### 3. Verify Installation

```bash
# Check health
curl http://localhost:8000/api/v1/health

# Expected response:
# {"status":"healthy","version":"1.0.0","timestamp":"..."}
```

### 4. Access API Documentation

Open your browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 5. Create Your First User

```bash
# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass123!@#"
  }'

# Expected response:
# {"id":"...","email":"user@example.com","name":"John Doe",...}
```

### 6. Login and Get Token

```bash
# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass123!@#"
  }'

# Expected response:
# {"access_token":"...","refresh_token":"...","token_type":"bearer"}
```

### 7. Access Protected Endpoints

```bash
# Get your profile (replace <TOKEN> with actual token)
curl http://localhost:8000/api/v1/profile \
  -H "Authorization: Bearer <TOKEN>"
```

## 🛠️ Quick Start without Docker

### 1. Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### 2. Setup

```bash
# Clone repository
git clone <repository-url>
cd user-management-api

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Edit .env with your database credentials
```

### 3. Start Dependencies

```bash
# Start PostgreSQL (example using Docker)
docker run -d -p 5432:5432 \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=userdb \
  postgres:15-alpine

# Start Redis (example using Docker)
docker run -d -p 6379:6379 redis:7-alpine
```

### 4. Initialize Database

```bash
# Run migrations
alembic upgrade head
```

### 5. Start Application

```bash
# Development mode
uvicorn app.main:app --reload

# Or using Make
make run
```

### 6. Verify Installation

Visit http://localhost:8000/docs

## 📝 Next Steps

### Create an Admin User

```python
# Run Python script to create admin
python -c "
from app.db.session import AsyncSessionLocal
from app.db.models.user import User, UserRole
from app.core.security import get_password_hash
import asyncio

async def create_admin():
    async with AsyncSessionLocal() as session:
        user = User(
            email='admin@example.com',
            name='Admin User',
            password_hash=get_password_hash('Admin123!@#'),
            role=UserRole.ADMIN,
            email_verified=True
        )
        session.add(user)
        await session.commit()
        print('Admin created: admin@example.com / Admin123!@#')

asyncio.run(create_admin())
"
```

### Or use Make command:

```bash
make create-admin
```

## 🧪 Run Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=app --cov-report=html

# Or using Make
make test
make test-cov
```

## 📊 Sample API Calls

### Register User
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","name":"Test User","password":"Test123!@#"}'
```

### Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"Test123!@#"}'
```

### Get Profile
```bash
curl http://localhost:8000/api/v1/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update Profile
```bash
curl -X PUT http://localhost:8000/api/v1/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"Updated Name"}'
```

### List Users (Admin Only)
```bash
curl http://localhost:8000/api/v1/users?page=1&size=10 \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

### Search Users
```bash
curl http://localhost:8000/api/v1/users/search?query=john \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🔧 Common Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f api

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "Description"

# Run tests
pytest

# Clean up
make clean
```

## ❓ Troubleshooting

### Port Already in Use
```bash
# Change port in docker-compose.yml or use different port
docker-compose down
# Edit docker-compose.yml to change port mappings
docker-compose up -d
```

### Database Connection Error
```bash
# Check if PostgreSQL is running
docker-compose ps

# Check database logs
docker-compose logs db

# Verify DATABASE_URL in .env
```

### Redis Connection Error
```bash
# Check if Redis is running
docker-compose ps

# Check Redis logs
docker-compose logs redis
```

## 📚 Learn More

- [Full Documentation](README.md)
- [API Documentation](http://localhost:8000/docs)
- [Architecture Guide](ARCHITECTURE.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Contributing Guide](CONTRIBUTING.md)

## 🎯 What's Next?

1. Explore the interactive API documentation at `/docs`
2. Try out different endpoints
3. Create users with different roles
4. Implement frontend integration
5. Customize for your use case

## 💡 Tips

- Use the Swagger UI at `/docs` to test all endpoints interactively
- Check the logs for debugging: `docker-compose logs -f api`
- All passwords must contain uppercase, lowercase, number, and special character
- Admin users can manage all users
- Regular users can only update their own profile

---

**Need Help?** Check the [README.md](README.md) or open an issue on GitHub.
