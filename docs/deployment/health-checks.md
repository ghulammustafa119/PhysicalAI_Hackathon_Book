# Deployment Verification and Health Check Procedures

## Overview
This document outlines the procedures for verifying successful deployments and performing ongoing health checks for the PhysicalAI Book project.

## Pre-Deployment Verification

### 1. Code Verification
- [ ] All tests pass (unit, integration, and end-to-end)
- [ ] Code has been reviewed and approved
- [ ] Security scans pass without critical vulnerabilities
- [ ] Dependencies are up-to-date and secure

### 2. Infrastructure Verification
- [ ] Database connections are configured
- [ ] Environment variables are set correctly
- [ ] SSL certificates are valid (if applicable)
- [ ] Domain names are properly configured

### 3. Resource Verification
- [ ] Sufficient compute resources allocated
- [ ] Database storage capacity verified
- [ ] Network bandwidth requirements met
- [ ] Backup systems are configured

## Post-Deployment Verification

### 1. Backend Health Checks
- [ ] API endpoints are accessible
- [ ] Database connections are established
- [ ] Vector database (Qdrant) is accessible
- [ ] Authentication/authorization systems work
- [ ] All required services are running

### 2. Frontend Health Checks
- [ ] Website is accessible at configured domain
- [ ] All pages load correctly
- [ ] Static assets (CSS, JS, images) load properly
- [ ] API integration works as expected
- [ ] User interface functions properly

### 3. Integration Health Checks
- [ ] Backend-Frontend communication works
- [ ] RAG functionality operates correctly
- [ ] Search functionality works
- [ ] User authentication flows work
- [ ] Personalization features function (when implemented)

## Automated Health Checks

### 1. API Health Endpoint
```bash
curl -f http://your-domain.com/health || exit 1
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-12-10T10:00:00Z",
  "services": {
    "backend": "healthy",
    "database": "healthy",
    "vector_db": "healthy"
  }
}
```

### 2. Frontend Health Check
```bash
curl -f http://your-domain.com || exit 1
```

### 3. RAG Service Check
```bash
curl -X POST http://your-domain.com/api/rag \
  -H "Content-Type: application/json" \
  -d '{"query": "health check", "top_k": 1}' || exit 1
```

## Monitoring and Alerting

### 1. System Metrics to Monitor
- CPU usage
- Memory usage
- Disk space
- Network I/O
- Database connection pool usage

### 2. Application Metrics to Monitor
- API response times (p95, p99)
- Error rates
- Request throughput
- Database query performance
- Vector search performance

### 3. Health Check Scripts

#### Backend Health Check Script
```bash
#!/bin/bash
# health-check.sh

BACKEND_URL=${BACKEND_URL:-"http://localhost:8000"}
TIMEOUT=10

echo "Checking backend health..."
if curl -f --max-time $TIMEOUT $BACKEND_URL/health; then
    echo "✓ Backend is healthy"
else
    echo "✗ Backend health check failed"
    exit 1
fi

echo "Checking RAG endpoint..."
if curl -f --max-time $TIMEOUT -X POST $BACKEND_URL/api/rag \
    -H "Content-Type: application/json" \
    -d '{"query": "test", "top_k": 1}'; then
    echo "✓ RAG endpoint is responsive"
else
    echo "✗ RAG endpoint check failed"
    exit 1
fi

echo "All health checks passed!"
```

#### Frontend Health Check Script
```bash
#!/bin/bash
# frontend-check.sh

FRONTEND_URL=${FRONTEND_URL:-"http://localhost:3000"}
TIMEOUT=15

echo "Checking frontend availability..."
if curl -f --max-time $TIMEOUT $FRONTEND_URL; then
    echo "✓ Frontend is accessible"
else
    echo "✗ Frontend is not accessible"
    exit 1
fi

echo "Checking static assets..."
ASSETS=("main.js" "main.css")
for asset in "${ASSETS[@]}"; do
    if curl -f --max-time $TIMEOUT $FRONTEND_URL/$asset > /dev/null 2>&1; then
        echo "✓ $asset is available"
    else
        echo "✗ $asset is not available"
        exit 1
    fi
done

echo "All frontend checks passed!"
```

## Ongoing Health Monitoring

### 1. Daily Checks
- [ ] Verify all services are running
- [ ] Check error logs for anomalies
- [ ] Monitor resource usage
- [ ] Verify backup jobs completed successfully

### 2. Weekly Checks
- [ ] Review performance metrics
- [ ] Check for security updates
- [ ] Verify monitoring and alerting systems
- [ ] Review deployment logs

### 3. Monthly Checks
- [ ] Security audit
- [ ] Performance optimization review
- [ ] Capacity planning
- [ ] Documentation updates

## Troubleshooting Common Issues

### 1. Service Not Responding
1. Check if the service process is running
2. Verify network connectivity
3. Check firewall rules
4. Review application logs

### 2. Database Connection Issues
1. Verify database service is running
2. Check connection string and credentials
3. Review network connectivity
4. Check database connection pool settings

### 3. Slow Performance
1. Check resource utilization
2. Review database query performance
3. Monitor network latency
4. Check for memory leaks

## Rollback Verification
If a deployment needs to be rolled back:
- [ ] Verify previous version is available
- [ ] Test critical functionality
- [ ] Monitor system stability
- [ ] Update monitoring and alerts as needed