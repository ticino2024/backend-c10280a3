# Quick Start Guide

This guide will help you get the User Management API up and running in minutes.

## Prerequisites

- Docker and Docker Compose (recommended)
- OR Python 3.11+, PostgreSQL 12+, and Redis 6+

## Option 1: Docker Compose (Recommended)

This is the fastest way to get started!

### 1. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd user-management-api

# Create environment file
cp .env.example .env
```

### 2. Start Services

```bash
docker-compose up -d
```

That's it! The API is now running at http://localhost:8000

### 3. Create Admin User (Optional)

```bash
docker-compose exec api python scripts/create_admin.py
```

Default admin credentials:
- Email: `admin@example.com`
- Password: `Admin@123`

### 4. Access API Documentation

Open your browser and visit:
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Option 2: Manual Setup

### 1. Setup Environment

```bash
# Clone the repository
git clone <repository-url>
cd user-management-api

# Run setup script
bash scripts/setup.sh

# Activate virtual environment
source venv/bin/activate
```

### 2. Configure Environment

Edit `.env` file and set:
```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/userdb
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here  # Generate a secure key!
```

### 3. Start Database Services

Make sure PostgreSQL and Redis are running:
```bash
# PostgreSQL on port 5432
# Redis on port 6379
```

### 4. Run Migrations

```bash
alembic upgrade head
```

### 5. Create Admin User (Optional)

```bash
python scripts/create_admin.py
```

### 6. Start Application

```bash
uvicorn app.main:app --reload
```

The API is now running at http://localhost:8000

## First API Call

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "name": "John Doe",
    "password": "SecurePass@123"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "SecurePass@123"
  }'
```

Save the `access_token` from the response.

### 3. Get Your Profile

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Testing with Swagger UI

1. Go to http://localhost:8000/api/docs
2. Click "Authorize" button
3. Enter your access token
4. Try out different endpoints!

## Common Commands

```bash
# View logs (Docker)
docker-compose logs -f api

# Stop services (Docker)
docker-compose down

# Run tests
pytest

# Run tests with coverage
pytest --cov=app

# Format code
make format

# Run linters
make lint
```

## Troubleshooting

### Port Already in Use

If port 8000 is already in use, change it in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Changed from 8000:8000
```

### Database Connection Error

Make sure PostgreSQL is running and the credentials in `.env` are correct.

### Redis Connection Error

Make sure Redis is running on port 6379 or update `REDIS_URL` in `.env`.

### Permission Denied

On Linux, you might need to run Docker commands with `sudo` or add your user to the docker group.

## Next Steps

1. Read the [README.md](README.md) for detailed documentation
2. Check [ARCHITECTURE.md](ARCHITECTURE.md) to understand the system design
3. Explore the API endpoints in Swagger UI
4. Run the test suite with `pytest`
5. Customize the application for your needs

## Security Note

⚠️ **Important**: Before deploying to production:
1. Change `SECRET_KEY` to a strong, random value
2. Set `DEBUG=False`
3. Configure proper CORS origins
4. Set up SSL/TLS certificates
5. Use strong passwords for database and Redis
6. Enable rate limiting
7. Configure proper SMTP settings

## Need Help?

- Check the [README.md](README.md) for detailed documentation
- Review the [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Open an issue on the repository

Happy coding! 🚀
