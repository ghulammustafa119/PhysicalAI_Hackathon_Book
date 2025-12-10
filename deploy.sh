#!/bin/bash

# Deployment script for PhysicalAI Book project
# This script automates the deployment of the PhysicalAI Book application

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="development"
FORCE_REBUILD=false
SKIP_TESTS=false
DRY_RUN=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        -e|--environment)
            ENVIRONMENT="$2"
            shift 2
            ;;
        -f|--force-rebuild)
            FORCE_REBUILD=true
            shift
            ;;
        -s|--skip-tests)
            SKIP_TESTS=true
            shift
            ;;
        -d|--dry-run)
            DRY_RUN=true
            shift
            ;;
        -h|--help)
            echo "Usage: $0 [OPTIONS]"
            echo "Deploy the PhysicalAI Book application"
            echo ""
            echo "Options:"
            echo "  -e, --environment ENV    Set environment (development, staging, production) [default: development]"
            echo "  -f, --force-rebuild      Force rebuild of Docker images"
            echo "  -s, --skip-tests         Skip running tests before deployment"
            echo "  -d, --dry-run            Show what would be executed without running"
            echo "  -h, --help               Show this help message"
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

echo -e "${BLUE}🚀 Starting PhysicalAI Book deployment...${NC}"
echo -e "${BLUE}Environment: $ENVIRONMENT${NC}"

# Validate environment
if [[ "$ENVIRONMENT" != "development" && "$ENVIRONMENT" != "staging" && "$ENVIRONMENT" != "production" ]]; then
    echo -e "${RED}Error: Environment must be one of: development, staging, production${NC}"
    exit 1
fi

# Load environment file
ENV_FILE=".env"
if [[ -f "$ENVIRONMENT.env" ]]; then
    ENV_FILE="$ENVIRONMENT.env"
fi

if [[ -f "$ENV_FILE" ]]; then
    echo -e "${BLUE}Loading environment variables from $ENV_FILE${NC}"
    # Source only non-comment, non-empty lines from the env file
    set -a  # automatically export all variables
    source $ENV_FILE
    set +a  # disable automatic export
else
    echo -e "${YELLOW}Warning: $ENV_FILE not found, using default values${NC}"
fi

# Function to run tests
run_tests() {
    if [[ "$SKIP_TESTS" == true ]]; then
        echo -e "${YELLOW}Skipping tests as requested${NC}"
        return 0
    fi

    echo -e "${BLUE}Running tests...${NC}"

    # Run backend tests
    if [[ -d "backend" ]]; then
        echo -e "${BLUE}Running backend tests...${NC}"
        cd backend
        if [[ -d "venv" ]]; then
            # Check for Unix-style venv first, then Windows-style
            if [[ -f "venv/bin/activate" ]]; then
                source venv/bin/activate
            elif [[ -f "venv/Scripts/activate" ]]; then
                source venv/Scripts/activate
            fi
        elif [[ -f "requirements.txt" ]]; then
            python -m venv venv
            if [[ -f "venv/bin/activate" ]]; then
                source venv/bin/activate
            elif [[ -f "venv/Scripts/activate" ]]; then
                source venv/Scripts/activate
            fi
            pip install -r requirements.txt
        fi
        if [[ -f "requirements.txt" ]]; then
            # Use Windows executables if available, otherwise use regular pip
            if [[ -f "venv/Scripts/pip.exe" ]]; then
                venv/Scripts/pip.exe install -r requirements.txt
            else
                pip install -r requirements.txt
            fi
        fi
        # Use Windows executables if available, otherwise use regular python
        if [[ -f "venv/Scripts/python.exe" ]]; then
            venv/Scripts/python.exe -m pytest tests/ -v --cov=src
        else
            python -m pytest tests/ -v --cov=src
        fi
        if [[ $? -ne 0 ]]; then
            echo -e "${RED}Backend tests failed${NC}"
            exit 1
        fi
        cd ..
    fi

    # Run frontend tests
    if [[ -d "frontend" ]]; then
        echo -e "${BLUE}Running frontend tests...${NC}"
        cd frontend
        npm ci
        npm test -- --passWithNoTests
        npm run build
        cd ..
    fi

    echo -e "${GREEN}✓ All tests passed${NC}"
}

# Function to prepare deployment
prepare_deployment() {
    echo -e "${BLUE}Preparing deployment for $ENVIRONMENT environment...${NC}"

    # Create environment-specific docker-compose file
    local compose_file="docker-compose.yml"
    local env_compose_file="docker-compose.$ENVIRONMENT.yml"

    if [[ -f "$env_compose_file" ]]; then
        compose_file="$compose_file -f $env_compose_file"
    fi

    # Set environment variables for docker-compose
    export COMPOSE_FILE=$compose_file
    export ENVIRONMENT=$ENVIRONMENT

    echo -e "${GREEN}✓ Deployment preparation complete${NC}"
}

# Function to build images
build_images() {
    echo -e "${BLUE}Building Docker images...${NC}"

    local build_args=""
    if [[ "$FORCE_REBUILD" == true ]]; then
        build_args="--build"
    fi

    if [[ "$DRY_RUN" == true ]]; then
        echo -e "${YELLOW}DRY RUN: Would execute: docker-compose up -d $build_args${NC}"
        return 0
    fi

    # Build and start services
    docker-compose up -d $build_args || {
        echo -e "${RED}Failed to start services${NC}"
        exit 1
    }

    echo -e "${GREEN}✓ Docker images built and services started${NC}"
}

# Function to run database migrations
run_migrations() {
    echo -e "${BLUE}Running database migrations...${NC}"

    if [[ "$DRY_RUN" == true ]]; then
        echo -e "${YELLOW}DRY RUN: Would run database migrations${NC}"
        return 0
    fi

    # Wait for database to be ready
    echo -e "${BLUE}Waiting for database to be ready...${NC}"
    sleep 10

    # Run migrations
    docker-compose exec backend python -m alembic upgrade head || {
        echo -e "${RED}Database migrations failed${NC}"
        exit 1
    }

    echo -e "${GREEN}✓ Database migrations completed${NC}"
}

# Function to run data ingestion
run_data_ingestion() {
    echo -e "${BLUE}Running data ingestion...${NC}"

    if [[ "$DRY_RUN" == true ]]; then
        echo -e "${YELLOW}DRY RUN: Would run data ingestion${NC}"
        return 0
    fi

    # Wait for all services to be ready
    echo -e "${BLUE}Waiting for services to be ready...${NC}"
    sleep 30

    # Run data ingestion
    docker-compose exec backend python -m src.services.data-ingestion || {
        echo -e "${RED}Data ingestion failed${NC}"
        exit 1
    }

    echo -e "${GREEN}✓ Data ingestion completed${NC}"
}

# Function to run health checks
run_health_checks() {
    echo -e "${BLUE}Running health checks...${NC}"

    if [[ "$DRY_RUN" == true ]]; then
        echo -e "${YELLOW}DRY RUN: Would run health checks${NC}"
        return 0
    fi

    # Wait for services to be fully ready
    sleep 20

    # Check backend health
    local backend_health=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health) || {
        echo -e "${YELLOW}Warning: Could not reach backend health endpoint${NC}"
    }

    if [[ "$backend_health" == "200" ]]; then
        echo -e "${GREEN}✓ Backend health check passed${NC}"
    else
        echo -e "${YELLOW}⚠ Backend health check returned: $backend_health${NC}"
    fi

    # Check frontend health
    local frontend_health=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000/) || {
        echo -e "${YELLOW}Warning: Could not reach frontend${NC}"
    }

    if [[ "$frontend_health" == "200" ]]; then
        echo -e "${GREEN}✓ Frontend health check passed${NC}"
    else
        echo -e "${YELLOW}⚠ Frontend health check returned: $frontend_health${NC}"
    fi

    echo -e "${GREEN}✓ Health checks completed${NC}"
}

# Function to display deployment status
show_status() {
    echo -e "${BLUE}Deployment status:${NC}"

    if [[ "$DRY_RUN" == true ]]; then
        echo -e "${YELLOW}DRY RUN: Would show status${NC}"
        return 0
    fi

    docker-compose ps
}

# Main deployment workflow
main() {
    echo -e "${BLUE}Starting deployment workflow...${NC}"

    # Run tests if not skipped
    run_tests

    # Prepare deployment
    prepare_deployment

    # Build images
    build_images

    # Run migrations
    run_migrations

    # Run data ingestion
    run_data_ingestion

    # Run health checks
    run_health_checks

    # Show deployment status
    show_status

    echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
    echo -e "${GREEN}Backend: http://localhost:8000${NC}"
    echo -e "${GREEN}Frontend: http://localhost:3000${NC}"

    if [[ "$ENVIRONMENT" == "production" ]]; then
        echo -e "${YELLOW}⚠️  Production deployment - monitor services carefully${NC}"
    fi
}

# Run the main function
main "$@"