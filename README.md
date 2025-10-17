# User Management API

A comprehensive user management system with authentication, authorization, and user profile management capabilities built with FastAPI, PostgreSQL, and Redis.

## 🚀 Features

- **User Authentication**: JWT-based authentication with access and refresh tokens
- **User Registration**: Create new accounts with email and password
- **Password Management**: Password reset via email
- **User Management**: Full CRUD operations for user accounts
- **Role-Based Access Control**: Admin, user, and moderator roles
- **User Profiles**: View and update user profile information
- **User Search**: Search users by name or email
- **Soft Deletes**: Mark users as inactive instead of permanent deletion
- **Caching**: Redis-based caching for improved performance
- **Rate Limiting**: Prevent API abuse with rate limiting
- **API Documentation**: Auto-generated OpenAPI/Swagger documentation
- **Comprehensive Testing**: Unit and integration tests with high coverage
- **Docker Support**: Easy deployment with Docker and Docker Compose

## 📋 Requirements

- Python 3.11+
- PostgreSQL 12+
- Redis 6+
- Docker and Docker Compose (optional)

## 🛠️ Technology Stack

- **FastAPI**: Modern, fast web framework for building APIs
- **PostgreSQL**: Robust relational database
- **SQLAlchemy**: Python SQL toolkit and ORM
- **Alembic**: Database migration tool
- **Redis**: In-memory data structure store for caching
- **JWT**: JSON Web Tokens for authentication
- **Pydantic**: Data validation using Python type annotations
- **Pytest**: Testing framework
- **Docker**: Containerization platform

## 📦 Installation

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd user-management-api
```

2. Create a `.env` file from the example:
```bash
cp .env.example .env
```

3. Update the `.env` file with your configuration (especially `SECRET_KEY` for production)

4. Start the services:
```bash
docker-compose up -d
```

5. The API will be available at `http://localhost:8000`

### Manual Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd user-management-api
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from the example:
```bash
cp .env.example .env
```

5. Update the `.env` file with your configuration

6. Start PostgreSQL and Redis:
```bash
# Make sure PostgreSQL and Redis are running
# PostgreSQL on port 5432
# Redis on port 6379
```

7. Run database migrations:
```bash
alembic upgrade head
```

8. Start the application:
```bash
uvicorn app.main:app --reload
```

9. The API will be available at `http://localhost:8000`

## 📚 API Documentation

Once the application is running, you can access:

- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **OpenAPI JSON**: http://localhost:8000/api/openapi.json

## 🔐 API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/auth/register` | Register a new user | No |
| POST | `/api/v1/auth/login` | Login and get tokens | No |
| POST | `/api/v1/auth/refresh` | Refresh access token | No |
| POST | `/api/v1/auth/forgot-password` | Request password reset | No |
| POST | `/api/v1/auth/reset-password` | Reset password | No |
| POST | `/api/v1/auth/logout` | Logout user | Yes |

### User Management Endpoints

| Method | Endpoint | Description | Auth Required | Role Required |
|--------|----------|-------------|---------------|---------------|
| GET | `/api/v1/users` | List all users | Yes | Admin |
| POST | `/api/v1/users` | Create a new user | Yes | Admin |
| GET | `/api/v1/users/{user_id}` | Get user by ID | Yes | Any |
| PUT | `/api/v1/users/{user_id}` | Update user | Yes | Self or Admin |
| DELETE | `/api/v1/users/{user_id}` | Delete user | Yes | Admin |
| GET | `/api/v1/users/search` | Search users | Yes | Any |

### Profile Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/profile` | Get current user profile | Yes |
| PUT | `/api/v1/profile` | Update current user profile | Yes |

### Health Check Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/v1/health` | Basic health check | No |
| GET | `/api/v1/health/db` | Database health check | No |
| GET | `/api/v1/health/redis` | Redis health check | No |

## 🔑 Authentication

The API uses JWT (JSON Web Tokens) for authentication. To access protected endpoints:

1. Register a new user or login to get tokens:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "YourPassword@123"}'
```

2. Use the access token in the Authorization header:
```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 👥 User Roles

- **USER**: Default role with basic permissions
- **MODERATOR**: Enhanced permissions for content moderation
- **ADMIN**: Full access to all resources and operations

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run with verbose output
pytest -v
```

## 🗄️ Database Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback migration:
```bash
alembic downgrade -1
```

View migration history:
```bash
alembic history
```

## 🐳 Docker Commands

Start services:
```bash
docker-compose up -d
```

Stop services:
```bash
docker-compose down
```

View logs:
```bash
docker-compose logs -f api
```

Rebuild containers:
```bash
docker-compose up -d --build
```

## 🔧 Configuration

Key environment variables (see `.env.example` for all options):

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Secret key for JWT encoding (change in production!)
- `ALLOWED_ORIGINS`: CORS allowed origins
- `SMTP_*`: Email configuration for password reset

## 📊 Project Structure

```
user-management-api/
├── app/
│   ├── api/
│   │   ├── deps.py              # API dependencies
│   │   └── routes/
│   │       └── v1/              # API version 1
│   │           ├── auth.py      # Authentication routes
│   │           ├── users.py     # User management routes
│   │           ├── profile.py   # Profile routes
│   │           ├── health.py    # Health check routes
│   │           └── router.py    # Router configuration
│   ├── core/
│   │   ├── config.py            # Application configuration
│   │   ├── security.py          # Security utilities
│   │   └── logging_config.py   # Logging configuration
│   ├── db/
│   │   ├── base.py              # Database base class
│   │   ├── session.py           # Database session
│   │   ├── models/              # SQLAlchemy models
│   │   └── repositories/        # Data access layer
│   ├── schemas/                 # Pydantic schemas
│   ├── services/                # Business logic
│   ├── utils/                   # Utility functions
│   └── main.py                  # Application entry point
├── alembic/                     # Database migrations
├── tests/                       # Test suite
├── docker-compose.yml           # Docker Compose configuration
├── Dockerfile                   # Docker image definition
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variables template
└── README.md                    # This file
```

## 🔒 Security Features

- **Password Hashing**: Bcrypt algorithm for secure password storage
- **JWT Tokens**: Secure authentication with access and refresh tokens
- **Rate Limiting**: Prevent abuse with request rate limiting
- **CORS**: Configurable Cross-Origin Resource Sharing
- **Security Headers**: HSTS, X-Content-Type-Options, X-Frame-Options, etc.
- **Input Validation**: Comprehensive validation with Pydantic
- **SQL Injection Prevention**: Parameterized queries with SQLAlchemy
- **Soft Deletes**: Preserve data integrity with soft deletion

## 📝 Example Usage

### Register a New User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "name": "John Doe",
    "password": "SecurePassword@123"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePassword@123"
  }'
```

### Get User Profile

```bash
curl -X GET "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Update Profile

```bash
curl -X PUT "http://localhost:8000/api/v1/profile" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "John Updated"}'
```

### List Users (Admin Only)

```bash
curl -X GET "http://localhost:8000/api/v1/users?page=1&size=10" \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

## 🚀 Production Deployment

For production deployment:

1. **Change the SECRET_KEY** in your `.env` file to a strong, random value
2. Set `ENV=production` and `DEBUG=False`
3. Configure proper SMTP settings for email
4. Use a production-grade database (PostgreSQL)
5. Set up SSL/TLS certificates for HTTPS
6. Configure proper CORS origins
7. Set up monitoring and logging
8. Use a production ASGI server (Uvicorn with Gunicorn)
9. Implement database backups
10. Set up health check monitoring

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License.

## 🐛 Known Issues

None at the moment. Please report any issues you find.

## 📞 Support

For support, please open an issue in the repository.

## 🎯 Roadmap

Future enhancements:
- [ ] Two-factor authentication (2FA)
- [ ] OAuth2 integration (Google, GitHub, etc.)
- [ ] Email verification
- [ ] Profile avatar upload
- [ ] Account activity logging
- [ ] Advanced user permissions system
- [ ] API rate limiting per user
- [ ] WebSocket support for real-time updates
- [ ] Admin dashboard
- [ ] User analytics

## ✅ Development Checklist

- [x] User authentication with JWT
- [x] User registration and login
- [x] Password reset functionality
- [x] User CRUD operations
- [x] Role-based access control
- [x] User search functionality
- [x] Profile management
- [x] Redis caching
- [x] Rate limiting
- [x] Comprehensive testing
- [x] Docker support
- [x] API documentation
- [x] Database migrations
- [x] Security headers
- [x] Error handling
- [x] Logging
