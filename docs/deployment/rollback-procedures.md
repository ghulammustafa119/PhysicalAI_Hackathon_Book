# Rollback Procedures for Production Deployments

## Overview
This document outlines the procedures for safely rolling back production deployments in case of critical issues. These procedures should be followed carefully to minimize downtime and data loss.

## Rollback Decision Criteria

### Immediate Rollback Triggers
- Complete service outage
- Data corruption or loss
- Security vulnerabilities
- Critical functionality failure
- Performance degradation affecting users

### Conditional Rollback Triggers
- Minor functionality issues affecting < 10% of users
- Performance degradation affecting < 25% of users
- Non-critical security concerns
- Monitoring system failures

## Pre-Rollback Checklist

### 1. Assessment
- [ ] Confirm the issue severity and impact
- [ ] Document the problem with evidence
- [ ] Determine if rollback is the best solution
- [ ] Notify stakeholders about potential rollback

### 2. Preparation
- [ ] Ensure previous version is available and stable
- [ ] Verify backup systems are operational
- [ ] Prepare rollback scripts/commands
- [ ] Assemble rollback team if needed

## Rollback Procedures

### 1. Frontend Rollback

#### For Static Hosting (S3/CloudFront)
```bash
# 1. List available backups
aws s3 ls s3://your-frontend-bucket-name --recursive

# 2. Restore from previous backup
aws s3 sync s3://your-frontend-bucket-name/backup-previous-date s3://your-frontend-bucket-name

# 3. Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
```

#### For Container-Based Deployment
```bash
# 1. Roll back to previous image
kubectl set image deployment/frontend-app frontend-app=frontend-app:previous-tag

# 2. Monitor rollout
kubectl rollout status deployment/frontend-app
```

### 2. Backend Rollback

#### For Container-Based Deployment
```bash
# 1. Roll back to previous image
kubectl set image deployment/backend-app backend-app=backend-app:previous-tag

# 2. Monitor rollout
kubectl rollout status deployment/backend-app

# 3. Verify health
curl -f http://your-backend-domain.com/health
```

#### For Heroku Deployment
```bash
# 1. View release history
heroku releases -a your-app-name

# 2. Roll back to specific release
heroku rollback v[previous-version-number] -a your-app-name
```

### 3. Database Rollback

#### For Neon Postgres
```sql
-- 1. Check current schema
SELECT version();

-- 2. If using migration system, rollback to previous version
-- Example with Alembic:
alembic downgrade previous_revision_id
```

#### For Qdrant Vector Database
- Roll back using previous backup if needed
- Ensure vector indexes are recreated properly
- Verify data integrity after rollback

## Rollback Execution Steps

### 1. Communication
1. Announce maintenance window to users
2. Notify internal teams about rollback
3. Document rollback start time

### 2. System Preparation
1. Stop new deployments
2. Pause automated monitoring alerts temporarily
3. Prepare for potential data inconsistencies

### 3. Rollback Execution
1. **Roll back frontend first** (to prevent UI issues)
   - [ ] Execute frontend rollback
   - [ ] Verify frontend is accessible
   - [ ] Test critical UI functionality

2. **Roll back backend next**
   - [ ] Execute backend rollback
   - [ ] Verify API endpoints are responsive
   - [ ] Test core functionality

3. **Verify database integrity**
   - [ ] Check database connectivity
   - [ ] Verify schema integrity
   - [ ] Test data access patterns

### 4. Verification
1. Test all critical functionality
2. Verify system health metrics
3. Confirm user access and functionality
4. Monitor for any issues

### 5. Communication
1. Announce rollback completion
2. Document the rollback in incident log
3. Schedule post-mortem if needed

## Rollback Safety Measures

### 1. Data Protection
- Ensure backups are available before rollback
- Test backup restoration process
- Verify data consistency after rollback

### 2. Configuration Management
- Maintain previous configuration versions
- Ensure environment variables remain consistent
- Verify secret management after rollback

### 3. Monitoring
- Monitor system performance during rollback
- Track error rates and response times
- Alert on any anomalies during process

## Rollback Automation

### GitHub Actions Rollback Workflow
```yaml
name: Rollback Production

on:
  workflow_dispatch:
    inputs:
      target_version:
        description: 'Target version to rollback to'
        required: true
        default: 'previous'

jobs:
  rollback:
    runs-on: ubuntu-latest
    environment: production

    steps:
    - name: Checkout code
      uses: actions/checkout@v4

    - name: Rollback backend
      env:
        DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
        KUBECONFIG: ${{ secrets.KUBECONFIG }}
      run: |
        # Execute rollback commands
        kubectl set image deployment/backend-app backend-app=backend-app:${{ github.event.inputs.target_version }}
        kubectl rollout status deployment/backend-app

    - name: Rollback frontend
      env:
        AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
        AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
      run: |
        # Execute rollback commands
        aws s3 sync s3://bucket/backup-${{ github.event.inputs.target_version }} s3://bucket/
        aws cloudfront create-invalidation --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} --paths "/*"

    - name: Verify rollback
      run: |
        # Run health checks
        ./scripts/health-check.sh
```

## Rollback Testing

### 1. Regular Testing Schedule
- [ ] Monthly rollback tests for critical systems
- [ ] Quarterly full-stack rollback tests
- [ ] Document lessons learned from tests

### 2. Test Scenarios
- [ ] Frontend-only rollback
- [ ] Backend-only rollback
- [ ] Full-stack rollback
- [ ] Database rollback

## Post-Rollback Actions

### 1. Verification
- [ ] Confirm all services are operational
- [ ] Verify data integrity
- [ ] Test user workflows
- [ ] Monitor performance metrics

### 2. Documentation
- [ ] Update incident documentation
- [ ] Record rollback duration and issues
- [ ] Document lessons learned
- [ ] Update procedures based on experience

### 3. Follow-up
- [ ] Schedule post-mortem meeting
- [ ] Implement fixes for original issue
- [ ] Plan for safer re-deployment
- [ ] Update monitoring and alerts

## Emergency Contacts
- On-call engineer: [Contact information]
- DevOps team: [Contact information]
- Security team: [Contact information]
- Management: [Contact information]

## Related Documentation
- Deployment procedures
- Monitoring and alerting setup
- Incident response procedures
- Backup and recovery procedures