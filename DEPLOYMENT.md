# Deployment Automation for PhysicalAI Book

This project includes comprehensive deployment automation to make it easy to deploy the PhysicalAI Book application to different environments.

## Prerequisites

- Docker and Docker Compose installed
- Git
- Bash shell (or WSL on Windows)

## Quick Start

### Development Deployment

1. Clone the repository:
```bash
git clone <repository-url>
cd Hackathon_PhysicalAI_Book
```

2. Copy the example environment file:
```bash
cp .env.example .env
```

3. Edit the `.env` file with your configuration (for development, the defaults should work)

4. Run the deployment script:
```bash
./deploy.sh
```

### Environment-Specific Deployment

You can deploy to different environments using the `--environment` flag:

```bash
# Deploy to staging
./deploy.sh --environment staging

# Deploy to production
./deploy.sh --environment production
```

## Deployment Script Options

The deployment script accepts the following options:

```bash
./deploy.sh [OPTIONS]

Options:
  -e, --environment ENV    Set environment (development, staging, production) [default: development]
  -f, --force-rebuild      Force rebuild of Docker images
  -s, --skip-tests         Skip running tests before deployment
  -d, --dry-run            Show what would be executed without running
  -h, --help               Show this help message
```

## Environment Configuration

The deployment supports different environments:

- **Development**: Uses default settings, suitable for local development
- **Staging**: Pre-production environment with staging-specific configurations
- **Production**: Production environment with production-specific configurations

Environment-specific configurations are loaded from:
- `.env` - Default environment variables
- `development.env` - Development-specific variables
- `staging.env` - Staging-specific variables
- `production.env` - Production-specific variables

## Services

The deployment includes:

1. **Backend**: FastAPI application running on port 8000
2. **Frontend**: Docusaurus application running on port 3000
3. **Database**: PostgreSQL database
4. **Vector Database**: Qdrant for RAG functionality
5. **Cache**: Redis for caching

## Docker Compose Files

- `docker-compose.yml` - Main compose file with base configuration
- `docker-compose.staging.yml` - Staging-specific overrides
- `docker-compose.production.yml` - Production-specific overrides

## Deployment Process

The deployment script performs the following steps:

1. **Validation**: Checks environment and configuration
2. **Testing**: Runs backend and frontend tests (unless skipped)
3. **Preparation**: Sets up environment-specific configurations
4. **Build**: Builds Docker images (with optional rebuild)
5. **Database Migration**: Runs database schema migrations
6. **Data Ingestion**: Ingests initial data into the vector database
7. **Health Checks**: Verifies all services are running correctly
8. **Status Report**: Shows the status of all deployed services

## Manual Docker Compose Usage

If you prefer to use Docker Compose directly:

```bash
# Development
docker-compose up -d

# Staging
docker-compose -f docker-compose.yml -f docker-compose.staging.yml up -d

# Production
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
```

## Troubleshooting

### Common Issues

1. **Port already in use**: Make sure ports 3000, 8000, 5432, 6333, and 6379 are available
2. **Insufficient resources**: Ensure your system has enough RAM and CPU
3. **Permission errors**: Make sure the deploy.sh script is executable (`chmod +x deploy.sh`)

### Health Checks

Check if services are running:
```bash
docker-compose ps
```

Check service logs:
```bash
docker-compose logs backend
docker-compose logs frontend
```

### Cleanup

To stop and remove all services:
```bash
docker-compose down
```

To stop, remove containers, networks, and volumes:
```bash
docker-compose down -v
```

## Security Considerations

- Never commit production secrets to version control
- Use environment variables for sensitive configuration
- Rotate API keys regularly
- Monitor access logs in production
- Use HTTPS in production environments