# ADR-003: Multi-Environment Deployment Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-10
- **Feature:** PhysicalAI Book Deployment
- **Context:** The PhysicalAI Book project requires a robust deployment architecture that supports multiple environments (development, staging, production) with consistent deployment processes, automated testing, and proper resource management. The architecture must handle both the FastAPI backend and Docusaurus frontend while ensuring security, scalability, and maintainability.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

Multi-Environment Containerized Deployment with Docker Compose and CI/CD Pipeline:

- **Container Orchestration**: Docker Compose for local development and simple production deployments
- **Service Architecture**:
  - Backend: FastAPI application with health checks and proper resource limits
  - Frontend: Docusaurus static site served via nginx with API proxy
  - Database: PostgreSQL with health checks and persistent volumes
  - Vector DB: Qdrant for RAG functionality with persistent storage
  - Cache: Redis for session management and caching
- **Environment Management**: Environment-specific compose files with resource constraints
- **Deployment Automation**: Bash script with environment flags, testing, and health checks
- **CI/CD Pipeline**: GitHub Actions with environment-specific deployments and validation
- **Build Tools**: Makefile for convenient deployment commands

## Consequences

### Positive

- Consistent deployment process across all environments
- Automated testing and validation before deployment
- Proper service dependencies and health checks
- Resource management and limits for production stability
- Security best practices (no volume mounts in production, environment isolation)
- Easy rollback and environment management
- Comprehensive documentation and usage guides
- Integrated frontend-backend proxying for clean API access

### Negative

- Additional complexity in configuration management
- Docker and containerization learning curve for team members
- Potential resource overhead from containerization
- Dependency on Docker ecosystem tools
- Increased initial setup time for new developers
- Need for proper secret management in production

## Alternatives Considered

Alternative A: Kubernetes-based deployment with Helm charts
- Pros: More robust orchestration, better scaling, enterprise features
- Cons: Higher complexity, steeper learning curve, overkill for current project size

Alternative B: Serverless deployment (Vercel/AWS Lambda)
- Pros: No infrastructure management, automatic scaling, cost-effective for low usage
- Cons: Less control over environment, potential cold start issues, vendor lock-in

Alternative C: Traditional VM deployment with Ansible
- Pros: More control, familiar to traditional ops teams, cost-effective for dedicated resources
- Cons: More manual setup, less consistency, harder to scale

Alternative D: Single environment deployment (just production)
- Pros: Simpler configuration, fewer moving parts
- Cons: No testing environment, higher risk of production issues, no staging validation

## References

- Feature Spec: PhysicalAI Book project requirements
- Implementation Plan: Deployment automation implementation
- Related ADRs: ADR-001 (CI/CD Pipeline Architecture), ADR-002 (Cloud Infrastructure Stack)
- Evaluator Evidence: Deployment automation testing and validation