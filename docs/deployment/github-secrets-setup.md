# GitHub Secrets Setup for Production Deployment

## Overview
This document outlines the required GitHub secrets for the PhysicalAI Book project deployment pipeline. These secrets should be configured in your GitHub repository settings under Secrets and variables.

## Required Secrets

### Backend Deployment Secrets
- `DEPLOY_TOKEN`: Token for deployment authentication
- `DOCKER_USERNAME`: Docker Hub username (if using Docker registry)
- `DOCKER_PASSWORD`: Docker Hub password/token (if using Docker registry)
- `HEROKU_API_KEY`: Heroku API key (if deploying to Heroku)
- `HEROKU_APP_NAME`: Heroku app name (if deploying to Heroku)

### Database Infrastructure Secrets
- `QDRANT_API_KEY`: API key for Qdrant vector database (if using cloud version)
- `QDRANT_URL`: URL for Qdrant vector database
- `NEON_DATABASE_URL`: Connection string for Neon Postgres database
- `NEON_PASSWORD`: Password for Neon database access

### Cloud Infrastructure Secrets
- `AWS_ACCESS_KEY_ID`: AWS access key ID (if using AWS services)
- `AWS_SECRET_ACCESS_KEY`: AWS secret access key (if using AWS services)
- `AWS_REGION`: AWS region (if using AWS services)
- `AWS_ECR_REGISTRY`: AWS ECR registry URL (if using ECS)
- `CLOUDFLARE_API_TOKEN`: Cloudflare API token (if using Cloudflare)

### Frontend Deployment Secrets
- `FRONTEND_DEPLOY_TOKEN`: Token for frontend deployment authentication
- `S3_BUCKET_NAME`: S3 bucket name for frontend hosting (if using AWS S3)
- `CLOUDFRONT_DISTRIBUTION_ID`: CloudFront distribution ID (if using CloudFront)

## Setup Instructions

### 1. Navigate to Repository Settings
1. Go to your GitHub repository
2. Click on "Settings" tab
3. In the left sidebar, click on "Secrets and variables" → "Actions"

### 2. Add Repository Secrets
1. Click "New repository secret" for each required secret
2. Enter the secret name as listed above
3. Enter the corresponding value
4. Click "Add secret"

### 3. Environment-Specific Secrets (Optional)
If you're using GitHub Environments for different deployment stages (dev, staging, prod):
1. Go to "Environments" in the Actions settings
2. Create environments as needed (e.g., "production")
3. Add environment-specific secrets under each environment

## Security Best Practices
- Rotate secrets regularly
- Use different secrets for different environments
- Never commit secrets to the repository
- Use GitHub's encrypted secrets feature
- Limit access to secrets to necessary team members only

## Verification
After setting up the secrets, verify that:
1. All required secrets are configured
2. Secrets have appropriate permissions
3. Deployment workflows can access the secrets
4. Test deployment to verify secret functionality