# Environment Variable Setup Guide

This document outlines the secure practices for managing environment variables in the PhysicalAI Book project.

## Environment Configuration

### Required Environment Variables

#### Qdrant Configuration
- `QDRANT_URL`: Your Qdrant instance URL (e.g., https://your-cluster.qdrant.tech:6333)
- `QDRANT_API_KEY`: Your Qdrant API key (keep this secret!)
- `QDRANT_COLLECTION_NAME`: Name of the collection to use (default: "documents")
- `QDRANT_VECTOR_SIZE`: Size of the vectors (default: 1536 for OpenAI embeddings)

#### Neon Postgres Configuration
- `DATABASE_URL`: Your Neon Postgres connection string (e.g., postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require)
- `DATABASE_POOL_MIN`: Minimum connection pool size (default: 1)
- `DATABASE_POOL_MAX`: Maximum connection pool size (default: 10)
- `DATABASE_SSL_MODE`: SSL mode for database connections (default: "require")

#### Application Configuration
- `LOG_LEVEL`: Logging level (default: "INFO")
- `DEBUG`: Enable debug mode (default: "False")

## Security Best Practices

### 1. Never Commit Sensitive Information
- The `.gitignore` file should exclude all `.env*` files
- Always verify that sensitive files are not being tracked by Git

### 2. Use Environment-Specific Files
- `.env.example`: Template with all required variables (no values)
- `.env.local`: Local development settings (should be in `.gitignore`)
- `.env.production`: Production settings (managed by deployment system)

### 3. Validate Required Variables
- Always validate that required environment variables are set at application startup
- Fail gracefully if critical variables are missing

### 4. Secure Transmission
- Use HTTPS/TLS for all external connections
- Ensure all database connections use SSL

## Setup Instructions

### 1. Copy the Example File
```bash
cp backend/.env.example backend/.env
```

### 2. Update with Your Values
Edit the `.env` file and add your specific values:
```bash
# Qdrant Configuration
QDRANT_URL=https://your-cluster.qdrant.tech:6333
QDRANT_API_KEY=your_secret_api_key_here

# Neon Postgres Configuration
DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require
```

### 3. Security Verification
Verify your `.env` file is properly ignored by Git:
```bash
git status
# Your .env file should not appear in untracked files
```

## Environment Validation Utility

The application includes a utility to validate required environment variables at startup. This utility will:
- Check for the presence of required variables
- Log warnings for missing non-critical variables
- Prevent application startup if critical variables are missing