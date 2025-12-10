# ADR-002: Cloud Infrastructure Stack - Qdrant and Neon Postgres

## Status
Accepted

## Date
2025-12-10

## Context
The PhysicalAI Book project requires a robust cloud infrastructure to support AI/ML operations and traditional data storage needs. The system needs to handle vector embeddings for AI operations while maintaining relational data for application state. We need to select appropriate technologies for vector storage, relational storage, environment management, and monitoring that work well together and support our performance, reliability, and cost requirements.

## Decision
We will implement the following cloud infrastructure stack:

- **Vector Database**: Qdrant (self-hosted for production, local for development) for vector embeddings and similarity search
- **Relational Database**: Neon Postgres for traditional relational data storage
- **Environment Management**: .env files with proper gitignore for configuration
- **Migration Tool**: Alembic for database schema management
- **Monitoring**: Structured JSON logging with health checks and metrics

### Components Details:
- Qdrant: Self-hosted option for production to maintain control and cost-effectiveness
- Neon Postgres: Leveraging serverless scaling and branching features
- Environment: .env approach with proper security practices for simplicity and portability
- Migration: Alembic-based workflow for schema evolution
- Logging: Structured JSON format for production observability

## Consequences

### Positive:
- Qdrant provides excellent performance for vector similarity searches needed for AI operations
- Neon Postgres offers serverless scaling and built-in branching for development workflows
- Self-hosted Qdrant provides cost control and operational flexibility
- Structured logging enables effective production monitoring and debugging
- Alembic provides reliable database migration management
- Simple .env approach is portable across different deployment environments

### Negative:
- Self-hosted Qdrant requires operational overhead for maintenance and scaling
- Learning curve for team members unfamiliar with Qdrant
- Neon Postgres may have vendor lock-in aspects
- Additional complexity of managing two different database systems
- Initial setup time for monitoring and alerting infrastructure

## Alternatives

### Alternative 1: Fully Managed Services
- Qdrant Cloud + AWS RDS PostgreSQL
- Pros: Less operational overhead, managed scaling
- Cons: Higher cost, less control over infrastructure

### Alternative 2: Single Database Solution
- PostgreSQL with pgvector extension for both relational and vector data
- Pros: Simpler architecture with single database system
- Cons: Less specialized for vector operations, potential performance tradeoffs

### Alternative 3: Different Vector Database
- Pinecone, Weaviate, or Vespa instead of Qdrant
- Pros: Potentially different feature sets or managed options
- Cons: Different learning curves, potentially different cost structures

### Alternative 4: Advanced Environment Management
- Cloud secret management (AWS Secrets Manager, Azure Key Vault, etc.)
- Pros: Enhanced security features, rotation capabilities
- Cons: Increased complexity, potential vendor lock-in, additional costs

## References
- specs/cloud-infra-setup/plan.md
- specs/cloud-infra-setup/spec.md
- docs/env-setup.md
- docs/monitoring-setup.md