# Deployment Architecture Diagram

```mermaid
graph TB
    subgraph "Cloud Infrastructure"
        A[Load Balancer]
        B[CDN]
    end

    subgraph "Application Layer"
        C[Frontend Service]
        D[Backend Service]
        E[Monitoring Service]
    end

    subgraph "Database Layer"
        F[PostgreSQL Cluster]
        G[Qdrant Cluster]
        H[Redis Cluster]
    end

    subgraph "CI/CD Pipeline"
        I[GitHub Actions]
        J[Docker Registry]
        K[Kubernetes Cluster]
    end

    subgraph "Development Tools"
        L[GitHub Repo]
        M[Issue Tracker]
        N[Monitoring Dashboard]
    end

    A --> C
    A --> D
    B --> C
    C --> F
    C --> G
    C --> H
    D --> F
    D --> G
    D --> H
    D --> E
    C --> E
    I --> J
    J --> K
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    E --> N
    L --> I
    M --> I

    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#f3e5f5
    style D fill:#f3e5f5
    style E fill:#f3e5f5
    style F fill:#e8f5e8
    style G fill:#e8f5e8
    style H fill:#e8f5f5
    style I fill:#fff3e0
    style J fill:#fff3e0
    style K fill:#fff3e0
    style L fill:#fce4ec
    style M fill:#fce4ec
    style N fill:#e1f5fe
```

## Description

The deployment architecture shows how the application is deployed in a cloud environment:

1. **Cloud Infrastructure**: Load balancer and CDN for global content delivery
2. **Application Layer**: Containerized services running the frontend and backend
3. **Database Layer**: Managed database clusters for different data needs
4. **CI/CD Pipeline**: Automated deployment pipeline using GitHub Actions
5. **Development Tools**: Supporting tools for development and monitoring