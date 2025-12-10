# Makefile for PhysicalAI Book Deployment

.PHONY: help dev staging production test clean logs status

# Default target
help:
	@echo "PhysicalAI Book Deployment Commands"
	@echo ""
	@echo "Usage:"
	@echo "  make dev         - Deploy to development environment"
	@echo "  make staging     - Deploy to staging environment"
	@echo "  make production  - Deploy to production environment"
	@echo "  make test        - Run tests before deployment"
	@echo "  make clean       - Stop and remove all services"
	@echo "  make logs        - Show service logs"
	@echo "  make status      - Show service status"
	@echo "  make migrate     - Run database migrations"
	@echo "  make ingest      - Run data ingestion"
	@echo ""

# Development deployment
dev:
	@echo "Deploying to development environment..."
	./deploy.sh --environment development

# Staging deployment
staging:
	@echo "Deploying to staging environment..."
	./deploy.sh --environment staging

# Production deployment
production:
	@echo "Deploying to production environment..."
	@read -p "Are you sure you want to deploy to production? (y/N) " -n 1 -r; echo
	@if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		./deploy.sh --environment production; \
	else \
		echo "Production deployment cancelled."; \
	fi

# Run tests
test:
	@echo "Running tests..."
	cd backend && python -m pytest tests/ -v
	cd frontend && npm test -- --passWithNoTests

# Clean up deployment
clean:
	@echo "Stopping and removing all services..."
	docker-compose down -v
	@echo "Cleanup complete."

# Show logs
logs:
	@echo "Showing service logs..."
	docker-compose logs -f

# Show status
status:
	@echo "Showing service status..."
	docker-compose ps

# Run database migrations
migrate:
	@echo "Running database migrations..."
	docker-compose exec backend python -m alembic upgrade head

# Run data ingestion
ingest:
	@echo "Running data ingestion..."
	docker-compose exec backend python -m src.services.data-ingestion

# Build images
build:
	@echo "Building Docker images..."
	docker-compose build

# Rebuild images
rebuild:
	@echo "Rebuilding Docker images..."
	docker-compose build --no-cache

# Shell into backend container
shell-backend:
	docker-compose exec backend bash

# Shell into frontend container
shell-frontend:
	docker-compose exec frontend sh