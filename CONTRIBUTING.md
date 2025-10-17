# Contributing Guide

Thank you for considering contributing to the User Management API! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers and help them learn
- Focus on constructive feedback
- Respect differing viewpoints and experiences

## How to Contribute

### Reporting Bugs

1. **Check existing issues** to avoid duplicates
2. **Use the bug report template** when creating a new issue
3. **Include detailed information**:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details (OS, Python version, etc.)
   - Error messages and stack traces

### Suggesting Enhancements

1. **Check existing issues** for similar suggestions
2. **Use the feature request template**
3. **Provide clear use cases** and rationale
4. **Consider implementation details** if possible

### Pull Requests

1. **Fork the repository**
2. **Create a feature branch** from `main`
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes** following the code style guidelines
4. **Add tests** for new functionality
5. **Update documentation** as needed
6. **Commit your changes** with clear messages
7. **Push to your fork** and create a pull request

## Development Setup

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Git

### Setup Steps

1. **Clone your fork**
   ```bash
   git clone https://github.com/your-username/user-management-api.git
   cd user-management-api
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment**
   ```bash
   cp .env.example .env
   # Edit .env with your local configuration
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Run tests**
   ```bash
   pytest
   ```

## Code Style Guidelines

### Python Style

Follow PEP 8 and use type hints:

```python
def create_user(user_data: UserCreate) -> User:
    """Create a new user.
    
    Args:
        user_data: User creation data
        
    Returns:
        Created user instance
    """
    # Implementation
    pass
```

### Docstrings

Use Google-style docstrings:

```python
def function_name(param1: str, param2: int) -> bool:
    """Brief description of function.
    
    Detailed description if needed.
    
    Args:
        param1: Description of param1
        param2: Description of param2
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When parameter is invalid
    """
    pass
```

### Imports

Organize imports in this order:

```python
# Standard library imports
import os
from typing import List

# Third-party imports
from fastapi import FastAPI
from pydantic import BaseModel

# Local imports
from app.core.config import settings
from app.schemas.user import UserCreate
```

## Testing Guidelines

### Writing Tests

1. **Test file naming**: `test_*.py`
2. **Test function naming**: `test_*`
3. **Use descriptive names**: `test_user_creation_with_valid_data`
4. **Follow AAA pattern**: Arrange, Act, Assert

```python
async def test_create_user_success(client: AsyncClient):
    """Test successful user creation."""
    # Arrange
    user_data = {
        "email": "test@example.com",
        "name": "Test User",
        "password": "Test123!@#"
    }
    
    # Act
    response = await client.post("/api/v1/users", json=user_data)
    
    # Assert
    assert response.status_code == 201
    assert response.json()["email"] == user_data["email"]
```

### Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test
pytest tests/test_auth.py::test_login_success
```

### Test Coverage

- Aim for **80%+ code coverage**
- Write tests for:
  - Happy path scenarios
  - Error cases
  - Edge cases
  - Authentication/Authorization

## Git Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples**:

```
feat(auth): add password reset functionality

Implement password reset flow with email verification.
Users can request a password reset token via email.

Closes #123
```

```
fix(users): handle duplicate email error correctly

Previously, duplicate email errors were not caught properly.
Now returns 409 Conflict with appropriate message.
```

### Branch Naming

- Feature: `feature/description`
- Bug fix: `fix/description`
- Hotfix: `hotfix/description`
- Documentation: `docs/description`

## Pull Request Process

### Before Submitting

- [ ] Code follows style guidelines
- [ ] Tests pass locally
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] No merge conflicts
- [ ] Commits are clean and well-organized

### PR Template

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
Describe tests added/modified

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Tests added/updated
- [ ] Documentation updated
- [ ] No new warnings
```

### Review Process

1. Maintainers will review within 48 hours
2. Address review comments
3. Keep PR focused and small
4. Be responsive to feedback

## Documentation

### Code Documentation

- Add docstrings to all functions and classes
- Keep README.md up to date
- Update API documentation (OpenAPI/Swagger)
- Add comments for complex logic

### Architecture Documentation

Update `ARCHITECTURE.md` for:
- New architectural decisions
- Design patterns
- Data models
- System interactions

## Release Process

1. Update version in `app/__init__.py`
2. Update CHANGELOG.md
3. Create git tag: `v1.0.0`
4. Create GitHub release
5. Build and publish Docker image

## Questions?

- Check existing documentation
- Search closed issues
- Open a discussion on GitHub
- Contact maintainers

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing! 🎉
