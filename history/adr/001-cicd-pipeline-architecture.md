# ADR-001: CI/CD Pipeline Architecture

> **Scope**: Document decision clusters, not individual technology choices. Group related decisions that work together (e.g., "Frontend Stack" not separate ADRs for framework, styling, deployment).

- **Status:** Accepted
- **Date:** 2025-12-10
- **Feature:** CI/CD Pipeline Architecture
- **Context:** The project requires a robust CI/CD pipeline to automate testing, building, and deployment of the Docusaurus frontend (to GitHub Pages) and FastAPI backend (to Render/Vercel/Fly.io), with proper handling of Qdrant and Neon database connections. The pipeline must support the 10-phase development workflow and ensure consistent, reliable deployments.

<!-- Significance checklist (ALL must be true to justify this ADR)
     1) Impact: Long-term consequence for architecture/platform/security?
     2) Alternatives: Multiple viable options considered with tradeoffs?
     3) Scope: Cross-cutting concern (not an isolated detail)?
     If any are false, prefer capturing as a PHR note instead of an ADR. -->

## Decision

- **CI/CD Platform**: GitHub Actions (integrated with repository, supports all required deployment targets)
- **Frontend Deployment**: GitHub Pages (free, integrated, suitable for Docusaurus static site)
- **Backend Deployment**: Render (managed platform, good Python/PostgreSQL/PostgreSQL support, free tier available)
- **Database Management**: Neon (PostgreSQL-compatible, serverless, integrates well with FastAPI)
- **Containerization**: Docker (for consistent environments, easier deployment to multiple platforms)
- **Testing Strategy**: pytest for backend, Jest for frontend, with coverage thresholds
- **Security Scanning**: Dependency vulnerability scanning, secret detection

## Consequences

### Positive

- Automated deployments reduce manual errors and deployment time
- Integrated with GitHub workflow for pull request checks and automated merges
- Cost-effective solution using free tiers where possible
- Consistent deployment process across environments
- Early detection of issues through automated testing
- Good integration with the chosen tech stack (Python, Node.js, PostgreSQL)
- Supports the 10-phase development workflow requirements

### Negative

- Vendor lock-in to GitHub Actions and Render platform
- Additional complexity in managing multiple deployment targets
- Potential rate limits or costs as project scales
- Requires management of deployment secrets and credentials
- Learning curve for complex pipeline configuration
- Potential for deployment failures due to external service dependencies

## Alternatives Considered

- **Alternative A**: Jenkins + self-hosted runners + AWS deployment
  - Why rejected: Higher complexity, more infrastructure to manage, higher costs for equivalent functionality

- **Alternative B**: GitLab CI/CD + GitLab Pages + Heroku
  - Why rejected: Would require migrating repository, Heroku's new pricing model less cost-effective

- **Alternative C**: CircleCI + Vercel + Railway
  - Why rejected: Additional monthly costs, Vercel may not be optimal for Docusaurus sites compared to GitHub Pages

- **Alternative D**: AWS CodePipeline + S3/CloudFront + ECS/Fargate
  - Why rejected: Significantly more complex, higher costs, over-engineered for project scope

## References

- Feature Spec: specs/master/spec.md
- Implementation Plan: specs/master/plan.md
- Related ADRs: none
- Evaluator Evidence: CLAUDE.md, constitution.md