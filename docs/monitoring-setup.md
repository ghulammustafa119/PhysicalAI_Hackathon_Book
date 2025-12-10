# Monitoring and Logging Setup Guide

This document outlines the monitoring and logging infrastructure for the PhysicalAI Book project.

## Logging Configuration

### Structured Logging
The application uses structured JSON logging for production environments to facilitate log analysis and monitoring. In development, standard formatted logging is used for readability.

### Log Levels
- `DEBUG`: Detailed information for development and troubleshooting
- `INFO`: General operational information
- `WARNING`: Potential issues that don't affect operation
- `ERROR`: Errors that affect operation but don't crash the application
- `CRITICAL`: Critical errors that may cause application failure

### Log Fields
Each log entry contains the following structured fields:
- `timestamp`: ISO 8601 formatted timestamp
- `level`: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `logger`: Name of the logger
- `message`: Log message
- `module`: Module where the log was generated
- `function`: Function where the log was generated
- `line`: Line number where the log was generated
- Additional context-specific fields

## Health Checks

### System Health
The application provides comprehensive health checks that verify:
- Database connectivity
- Qdrant vector database connectivity
- Overall system status

### Health Check Endpoints
- `GET /health`: Returns overall system health status
- `GET /metrics`: Returns system metrics and statistics

## Monitoring Implementation

### Application Metrics
The monitoring service tracks:
- Database connection pool statistics
- Qdrant collection information
- Request/response times
- Error rates
- System resource usage

### Request Tracking
- Each request is assigned a unique request ID
- Request ID is included in all related log entries
- Request ID is returned in the response headers (`X-Request-ID`)

## Setup Instructions

### 1. Environment Configuration
Ensure the following environment variables are set:
```bash
LOG_LEVEL=INFO  # Set to DEBUG for more detailed logs in development
DEBUG=False     # Set to True for development to use formatted logs instead of JSON
```

### 2. Integration with Application
The logging and monitoring services are automatically initialized when the application starts. The services are available as singletons:
- `src.utils.logger` for logging
- `src.services.monitoring-service` for monitoring
- `src.middleware.logging-middleware` for request logging

### 3. Using the Logging Service
```python
from src.utils.logger import get_logger

logger = get_logger(__name__)
logger.info("This is an info message")
logger.error("This is an error message", extra={"context": "additional_info"})
```

### 4. Using the Monitoring Service
```python
from src.services.monitoring-service import monitoring_service

# Run a health check
health_status = monitoring_service.run_health_check()
print(f"System status: {health_status.status}")

# Get system metrics
metrics = monitoring_service.get_system_metrics()
print(f"Metrics: {metrics}")
```

## Production Considerations

### Log Management
- Configure log rotation to prevent disk space issues
- Set up log aggregation for centralized logging
- Ensure sensitive information is not logged

### Monitoring Best Practices
- Set up alerts for critical health check failures
- Monitor database connection pool metrics
- Track request response times and error rates
- Set up dashboards for key metrics

### Security Considerations
- Ensure logs don't contain sensitive information
- Protect access to health check endpoints in production
- Use secure transport for log aggregation systems