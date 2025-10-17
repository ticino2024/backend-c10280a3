.PHONY: help install run test lint format clean docker-up docker-down migrate

help:
	@echo "Available commands:"
	@echo "  install      - Install dependencies"
	@echo "  run          - Run the application locally"
	@echo "  test         - Run tests"
	@echo "  test-cov     - Run tests with coverage"
	@echo "  lint         - Run linters"
	@echo "  format       - Format code"
	@echo "  clean        - Clean up temporary files"
	@echo "  docker-up    - Start Docker containers"
	@echo "  docker-down  - Stop Docker containers"
	@echo "  migrate      - Run database migrations"
	@echo "  migration    - Create new migration"

install:
	pip install -r requirements.txt

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

test:
	pytest -v

test-cov:
	pytest --cov=app --cov-report=html --cov-report=term-missing

lint:
	@echo "Linting not configured. Install ruff or flake8 if needed."

format:
	@echo "Formatting not configured. Install black if needed."

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache htmlcov .coverage
	rm -f test.db

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f api

migrate:
	alembic upgrade head

migration:
	@read -p "Enter migration message: " msg; \
	alembic revision --autogenerate -m "$$msg"

db-downgrade:
	alembic downgrade -1

db-history:
	alembic history

create-admin:
	@echo "Creating admin user..."
	@python -c "from app.db.session import AsyncSessionLocal; \
	from app.db.models.user import User, UserRole; \
	from app.core.security import get_password_hash; \
	import asyncio; \
	async def create_admin(): \
		async with AsyncSessionLocal() as session: \
			user = User(email='admin@example.com', name='Admin', password_hash=get_password_hash('Admin123!@#'), role=UserRole.ADMIN); \
			session.add(user); \
			await session.commit(); \
			print('Admin user created: admin@example.com / Admin123!@#'); \
	asyncio.run(create_admin())"
