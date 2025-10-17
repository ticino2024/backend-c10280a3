# Architecture Documentation

## System Architecture

The User Management API follows a layered architecture pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                      API Layer (FastAPI)                     │
│  - Route handlers                                            │
│  - Request/Response validation (Pydantic)                    │
│  - Authentication middleware                                 │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                    Service Layer                             │
│  - Business logic                                            │
│  - Data validation                                           │
│  - Cache management                                          │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                  Repository Layer                            │
│  - Data access logic                                         │
│  - Database queries                                          │
│  - ORM operations                                            │
└─────────────────────┬───────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────┐
│                   Data Layer                                 │
│  - PostgreSQL (Primary database)                             │
│  - Redis (Cache & session storage)                           │
└─────────────────────────────────────────────────────────────┘
```

## Component Overview

### 1. API Layer (`app/api/`)

**Responsibilities:**
- Handle HTTP requests and responses
- Route management
- Input validation via Pydantic schemas
- Authentication and authorization
- Rate limiting
- CORS handling

**Key Components:**
- `deps.py`: Dependency injection for authentication and authorization
- `routes/v1/`: API version 1 endpoints
  - `auth.py`: Authentication endpoints
  - `users.py`: User management endpoints
  - `profile.py`: User profile endpoints
  - `health.py`: Health check endpoints

### 2. Service Layer (`app/services/`)

**Responsibilities:**
- Implement business logic
- Coordinate between repositories
- Handle caching strategies
- Manage transactions
- Enforce business rules

**Key Components:**
- `user_service.py`: User management business logic
- `auth_service.py`: Authentication and token management

### 3. Repository Layer (`app/db/repositories/`)

**Responsibilities:**
- Data access abstraction
- Database query execution
- ORM operations
- Data persistence

**Key Components:**
- `user_repository.py`: User data access operations

### 4. Data Models (`app/db/models/`)

**Responsibilities:**
- Define database schema
- Represent data entities
- Define relationships

**Key Components:**
- `user.py`: User model with role enumeration

### 5. Schemas (`app/schemas/`)

**Responsibilities:**
- Request/response validation
- Data serialization
- Type checking

**Key Components:**
- `user.py`: User-related schemas
- `auth.py`: Authentication schemas
- `profile.py`: Profile schemas
- `common.py`: Common response schemas

## Data Flow

### Authentication Flow

```
1. User sends login credentials
   ↓
2. API validates request format (Pydantic)
   ↓
3. AuthService verifies credentials
   ↓
4. UserRepository fetches user from database
   ↓
5. Password verification (bcrypt)
   ↓
6. Generate JWT tokens (access + refresh)
   ↓
7. Store refresh token in Redis
   ↓
8. Return tokens to client
```

### Protected Endpoint Flow

```
1. Client sends request with JWT token
   ↓
2. API extracts and verifies token
   ↓
3. Extract user ID from token payload
   ↓
4. Check user permissions (if required)
   ↓
5. Execute business logic in Service layer
   ↓
6. Repository performs database operations
   ↓
7. Return response to client
```

### Caching Strategy

```
1. Request for user data
   ↓
2. Check Redis cache
   ├─ Cache hit → Return cached data
   └─ Cache miss ↓
3. Fetch from PostgreSQL
   ↓
4. Store in Redis cache (5 min TTL)
   ↓
5. Return data to client
```

## Database Design

### Users Table

```sql
CREATE TABLE users (
    id VARCHAR PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'user',
    is_active BOOLEAN NOT NULL DEFAULT true,
    email_verified BOOLEAN NOT NULL DEFAULT false,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE,
    last_login TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);
```

## Security Architecture

### Authentication

- **JWT-based**: Stateless authentication using JSON Web Tokens
- **Token Types**: 
  - Access Token: Short-lived (30 minutes)
  - Refresh Token: Long-lived (7 days)
- **Token Storage**: Refresh tokens stored in Redis

### Authorization

- **Role-Based Access Control (RBAC)**: Three roles (admin, moderator, user)
- **Dependency Injection**: Permission checks via FastAPI dependencies
- **Endpoint Protection**: Decorators for role requirements

### Password Security

- **Hashing**: Bcrypt with salt
- **Validation**: Strong password requirements
- **Reset**: Secure token-based password reset

### API Security

- **Rate Limiting**: Redis-based rate limiting (60 req/min)
- **CORS**: Configurable cross-origin policies
- **Security Headers**: HSTS, X-Frame-Options, etc.
- **Input Validation**: Comprehensive Pydantic validation

## Caching Strategy

### Cache Keys

- User data: `user:{user_id}`
- Rate limiting: `rate_limit:{ip_address}`
- Refresh tokens: `refresh_token:{user_id}`
- Password reset: `password_reset:{token}`

### Cache TTL

- User data: 5 minutes
- Rate limit: 1 minute
- Refresh token: 7 days
- Password reset: 1 hour

### Cache Invalidation

- On user update: Delete `user:{user_id}`
- On user delete: Delete `user:{user_id}`
- On logout: Delete `refresh_token:{user_id}`
- On password reset: Delete `password_reset:{token}`

## Error Handling

### Error Levels

1. **Validation Errors (422)**: Pydantic validation failures
2. **Authentication Errors (401)**: Invalid or missing credentials
3. **Authorization Errors (403)**: Insufficient permissions
4. **Not Found Errors (404)**: Resource not found
5. **Conflict Errors (409)**: Duplicate resources
6. **Rate Limit Errors (429)**: Too many requests
7. **Server Errors (500)**: Unexpected errors

### Error Response Format

```json
{
    "detail": "Error message",
    "error_code": "ERROR_CODE",
    "timestamp": "2023-01-01T00:00:00Z"
}
```

## Testing Strategy

### Test Levels

1. **Unit Tests**: Individual functions and methods
2. **Integration Tests**: API endpoints with database
3. **End-to-End Tests**: Complete user workflows

### Test Coverage

- Target: 80% code coverage
- Focus: Critical paths and edge cases
- Tools: pytest, pytest-asyncio, pytest-cov

### Test Database

- SQLite for fast, isolated tests
- Fixtures for test data
- Transaction rollback for isolation

## Deployment Architecture

### Docker Compose (Development)

```
┌─────────────┐
│   FastAPI   │
│  Container  │
└──────┬──────┘
       │
   ┌───▼───┬─────────┐
   │       │         │
┌──▼──┐ ┌──▼──┐  ┌──▼──┐
│ DB  │ │Redis│  │Email│
└─────┘ └─────┘  └─────┘
```

### Production (Recommended)

```
         ┌──────────────┐
         │ Load Balancer│
         └──────┬───────┘
                │
    ┌───────────┴───────────┐
    │                       │
┌───▼───┐              ┌────▼───┐
│FastAPI│              │FastAPI │
│   1   │              │   2    │
└───┬───┘              └────┬───┘
    │                       │
    └───────────┬───────────┘
                │
    ┌───────────┴───────────┐
    │                       │
┌───▼───┐              ┌────▼───┐
│  DB   │              │ Redis  │
│Primary│              │Cluster │
└───┬───┘              └────────┘
    │
┌───▼───┐
│  DB   │
│Replica│
└───────┘
```

## Performance Considerations

### Database Optimization

- **Indexes**: Created on frequently queried columns
- **Connection Pooling**: 10 connections with 20 overflow
- **Async Operations**: Non-blocking database queries
- **Query Optimization**: Proper use of eager loading

### Caching

- **Redis**: In-memory cache for fast access
- **Cache-Aside Pattern**: Lazy loading with TTL
- **Batch Operations**: Reduce database round trips

### API Performance

- **Async/Await**: Non-blocking I/O operations
- **Pagination**: Limit result set size
- **Rate Limiting**: Prevent abuse
- **Response Compression**: Reduce bandwidth

## Monitoring and Logging

### Logging Levels

- **DEBUG**: Development debugging
- **INFO**: General information
- **WARNING**: Warning messages
- **ERROR**: Error messages
- **CRITICAL**: Critical issues

### Log Format

- **Development**: Human-readable format
- **Production**: JSON format for log aggregation

### Metrics to Monitor

- Request rate
- Response time
- Error rate
- Database query time
- Cache hit rate
- Active connections

## Scalability

### Horizontal Scaling

- Stateless API design
- External session storage (Redis)
- Load balancer support
- Database connection pooling

### Vertical Scaling

- Async operations
- Connection pooling
- Caching strategy
- Query optimization

## Future Enhancements

1. **Microservices**: Split into separate services
2. **Message Queue**: Async task processing
3. **CDN**: Static content delivery
4. **Multi-region**: Geographic distribution
5. **Auto-scaling**: Dynamic resource allocation
