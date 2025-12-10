# CI/CD Pipeline Documentation

This repository uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline consists of several workflows that handle different aspects of the development and deployment process.

## Workflows

### 1. CI/CD Pipeline (`ci-cd-pipeline.yml`)
Main workflow that runs on every push to the `main` branch and on pull requests. It includes:

- **Frontend Tests**: Runs linting, type checking, testing, and building of the Docusaurus frontend
- **Backend Tests**: Runs linting, type checking, testing, and building of the FastAPI backend
- **Deploy Preview**: Creates preview deployments for pull requests
- **Deploy Production**: Deploys to production when changes are pushed to the `main` branch

### 2. Frontend Deployment (`frontend-deploy.yml`)
Handles deployment of the frontend application specifically. Triggers when changes are made to frontend files.

### 3. Backend Deployment (`backend-deploy.yml`)
Handles deployment of the backend application specifically. Triggers when changes are made to backend files.

### 4. Lint and Test (`lint-test.yml`)
Comprehensive linting and testing workflow that runs on every push and pull request.

## Features

### Caching Strategies
- **Node.js modules**: Cached using npm cache and node_modules directory
- **Python dependencies**: Cached using pip cache
- **Docker layers**: Cached during Docker builds

### Error Handling & Retry Logic
- **Timeouts**: Each step has appropriate timeout limits
- **Retry mechanism**: Deployment steps include retry logic (up to 2 retries)
- **Continue on error**: Non-critical steps use `continue-on-error: true`
- **Fail-fast**: Configured appropriately for each workflow

### Security Scanning
- **Frontend**: npm audit for vulnerability scanning
- **Backend**: Bandit and Safety for Python security scanning
- **Container**: Trivy for Docker image security scanning

### Deployment Options
The pipeline supports deployment to multiple platforms:

#### Frontend
- Netlify
- AWS S3 + CloudFront
- GitHub Pages

#### Backend
- Docker container registry
- AWS ECS
- Heroku

## Secrets Required

The following secrets should be configured in your GitHub repository:

### General
- `DEPLOY_TOKEN`: General deployment token

### AWS
- `AWS_ACCESS_KEY_ID`: AWS access key ID
- `AWS_SECRET_ACCESS_KEY`: AWS secret access key
- `AWS_REGION`: AWS region (for ECS deployment)
- `AWS_ECR_REGISTRY`: AWS ECR registry URL (for ECS deployment)
- `CLOUDFRONT_DISTRIBUTION_ID`: CloudFront distribution ID (for S3 deployments)

### Docker
- `DOCKER_USERNAME`: Docker Hub username
- `DOCKER_PASSWORD`: Docker Hub password

### Netlify
- `NETLIFY_AUTH_TOKEN`: Netlify authentication token
- `NETLIFY_SITE_ID`: Netlify site ID

### Heroku
- `HEROKU_API_KEY`: Heroku API key
- `HEROKU_APP_NAME`: Heroku app name

### Cloudflare
- `CLOUDFLARE_API_TOKEN`: Cloudflare API token

## Environments

The pipeline uses GitHub Environments for production deployments, which allows for:
- Required reviewers
- Deployment branches restrictions
- Environment variables and secrets

## Concurrency

Concurrency controls are implemented to prevent overlapping deployments:
- Production deployments are limited to one at a time
- Frontend and backend deployments have separate concurrency groups

## Artifacts

Test results and coverage reports are uploaded as artifacts for review:
- Frontend coverage reports
- Backend coverage reports
- Test result summaries

## Branch Protection

Recommended branch protection rules for the `main` branch:
- Require pull request reviews
- Require status checks to pass before merging
- Require branches to be up to date before merging
- Include administrators in restrictions