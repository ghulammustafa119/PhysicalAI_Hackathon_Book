# PhysicalAI Book - Production Deployment Guide

## Overview
This document provides a comprehensive guide for deploying the PhysicalAI Book project to production. It covers infrastructure setup, deployment procedures, verification steps, and operational procedures.

## Architecture Overview

### Components
1. **Frontend**: Docusaurus-based static website
2. **Backend**: FastAPI application with RAG capabilities
3. **Vector Database**: Qdrant for AI/ML operations
4. **Relational Database**: Neon Postgres for user data
5. **CDN**: For static asset delivery
6. **Monitoring**: Health checks and alerting systems

### Deployment Flow
```
GitHub → CI/CD Pipeline → Container Registry → Kubernetes/AWS → Production
```

## Prerequisites

### Infrastructure Requirements
- Container registry (Docker Hub, AWS ECR, etc.)
- Kubernetes cluster OR cloud platform (AWS, Heroku, etc.)
- Qdrant vector database (cloud or self-hosted)
- Neon Postgres database
- CDN for static assets (CloudFront, Cloudflare, etc.)
- SSL certificates

### Required Tools
- Docker
- Kubernetes CLI (kubectl) - if using K8s
- AWS CLI - if using AWS services
- GitHub CLI
- Git

## Infrastructure Setup

### 1. Database Infrastructure
1. Set up Neon Postgres database
   - Create database instance
   - Configure connection pooling
   - Set up SSL certificates
   - Create required databases and users

2. Set up Qdrant vector database
   - Configure API keys
   - Set up collections for document embeddings
   - Configure security and access controls

### 2. Container Registry
1. Create container registry account
2. Set up authentication
3. Configure image lifecycle policies
4. Set up security scanning

### 3. CDN Setup
1. Configure CDN for static assets
2. Set up SSL certificates
3. Configure caching policies
4. Set up custom domain

## Deployment Configuration

### Environment Variables
Create the following environment files:

#### Backend (.env)
```
DATABASE_URL=your_neon_connection_string
QDRANT_URL=your_qdrant_endpoint
QDRANT_API_KEY=your_qdrant_api_key
SECRET_KEY=your_secret_key
DEBUG=false
ALLOWED_HOSTS=your_domain.com
```

#### Frontend (.env)
```
REACT_APP_API_URL=your_backend_url
REACT_APP_SITE_URL=your_frontend_url
```

### GitHub Secrets Setup
Configure the following secrets in GitHub repository settings:

```
# Backend Deployment
DEPLOY_TOKEN
DOCKER_USERNAME
DOCKER_PASSWORD
HEROKU_API_KEY
HEROKU_APP_NAME

# Database Infrastructure
QDRANT_API_KEY
QDRANT_URL
NEON_DATABASE_URL
NEON_PASSWORD

# Cloud Infrastructure
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
AWS_REGION
AWS_ECR_REGISTRY
CLOUDFLARE_API_TOKEN

# Frontend Deployment
S3_BUCKET_NAME
CLOUDFRONT_DISTRIBUTION_ID
```

## Deployment Process

### 1. Automated Deployment (Recommended)
The deployment is handled automatically via GitHub Actions when changes are pushed to the `main` branch:

1. Code is pushed to `main` branch
2. CI/CD pipeline runs tests and security scans
3. Docker images are built for backend
4. Frontend is built and optimized
5. Images are pushed to container registry
6. Deployment is performed to production environment

### 2. Manual Deployment (Alternative)
If needed, you can perform manual deployment:

#### Backend Manual Deployment
```bash
# Build backend Docker image
cd backend
docker build -t backend-app:latest .

# Tag and push to registry
docker tag backend-app:latest your-registry/backend-app:latest
docker push your-registry/backend-app:latest

# Deploy to Kubernetes
kubectl set image deployment/backend-app backend-app=your-registry/backend-app:latest
kubectl rollout status deployment/backend-app
```

#### Frontend Manual Deployment
```bash
# Build frontend
cd frontend
npm run build

# Deploy to S3 (example)
aws s3 sync build/ s3://your-frontend-bucket --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
```

## Health Checks and Monitoring

### Health Check Endpoints
- Backend: `https://your-domain.com/health`
- Frontend: `https://your-domain.com/`
- RAG API: `https://your-domain.com/api/rag`

### Monitoring Setup
1. Configure application logging
2. Set up performance monitoring
3. Configure alerting for critical metrics
4. Set up uptime monitoring

### Health Check Script
```bash
#!/bin/bash
# deploy/health-check.sh

set -e

BACKEND_URL=${BACKEND_URL:-"https://your-backend-domain.com"}
FRONTEND_URL=${FRONTEND_URL:-"https://your-frontend-domain.com"}

echo "Starting deployment health checks..."

# Check backend health
echo "Checking backend health..."
if curl -f --max-time 10 $BACKEND_URL/health; then
    echo "✓ Backend is healthy"
else
    echo "✗ Backend health check failed"
    exit 1
fi

# Check RAG functionality
echo "Checking RAG functionality..."
if curl -f --max-time 15 -X POST $BACKEND_URL/api/rag \
    -H "Content-Type: application/json" \
    -d '{"query": "test query", "top_k": 1}'; then
    echo "✓ RAG functionality is working"
else
    echo "✗ RAG functionality check failed"
    exit 1
fi

# Check frontend
echo "Checking frontend availability..."
if curl -f --max-time 10 $FRONTEND_URL; then
    echo "✓ Frontend is accessible"
else
    echo "✗ Frontend is not accessible"
    exit 1
fi

echo "All health checks passed! Deployment is successful."
```

## Rollback Procedures

In case of deployment issues, follow the rollback procedures documented in `docs/deployment/rollback-procedures.md`.

## Security Considerations

### 1. Secrets Management
- Never commit secrets to version control
- Use environment variables for configuration
- Rotate secrets regularly
- Limit access to production secrets

### 2. Network Security
- Use HTTPS for all communications
- Configure proper firewall rules
- Implement rate limiting
- Use CDN for DDoS protection

### 3. Database Security
- Enable SSL for all database connections
- Use strong passwords
- Implement connection pooling
- Regular security updates

## Performance Optimization

### 1. Frontend Optimization
- Enable gzip compression
- Optimize images and assets
- Implement caching strategies
- Use CDN for static assets

### 2. Backend Optimization
- Implement proper indexing
- Optimize database queries
- Use connection pooling
- Implement caching where appropriate

### 3. Vector Database Optimization
- Optimize vector indexing
- Configure proper memory allocation
- Monitor query performance
- Implement proper collection sharding

## Maintenance Procedures

### 1. Regular Maintenance
- Monitor system performance
- Review logs regularly
- Update dependencies
- Perform security scans

### 2. Backup Procedures
- Database backups (daily)
- Configuration backups
- Application data backups
- Test backup restoration regularly

### 3. Update Procedures
- Test updates in staging first
- Schedule maintenance windows
- Communicate with users
- Monitor after updates

## Troubleshooting

### Common Issues
1. **Deployment fails**: Check logs and verify secrets
2. **Database connection issues**: Verify connection strings and credentials
3. **Performance issues**: Check resource utilization and optimize queries
4. **SSL certificate issues**: Verify certificate configuration

### Support Resources
- GitHub repository: [repo-url]
- Documentation: [docs-url]
- Issue tracker: [issues-url]

## Contact Information
- DevOps team: [email]
- Support: [email]
- Emergency contact: [phone]

## Related Documentation
- Infrastructure setup guide
- Security configuration
- Monitoring and alerting setup
- Backup and recovery procedures