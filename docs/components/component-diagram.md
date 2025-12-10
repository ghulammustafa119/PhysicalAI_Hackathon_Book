# Component Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface Components"
        A[Homepage]
        B[Chapter Pages]
        C[Chatbot Widget]
        D[Personalization Panel]
        E[Language Toggle]
        F[Lab Simulation]
    end

    subgraph "Core Services"
        G[Content Service]
        H[Chat Service]
        I[Personalization Service]
        J[Translation Service]
        K[Lab Interaction Service]
    end

    subgraph "Data Management"
        L[Document Ingestor]
        M[Vector Store Manager]
        N[User Preferences DB]
        O[Content DB]
    end

    subgraph "AI Services"
        P[LLM Interface]
        Q[Embedding Generator]
        R[Context Analyzer]
        S[Response Generator]
    end

    A --> G
    B --> G
    C --> H
    D --> I
    E --> J
    F --> K

    G --> L
    G --> O
    H --> P
    H --> R
    I --> N
    J --> P
    K --> P

    L --> M
    L --> Q
    M --> Q
    P --> S
    R --> S
    S --> H
    S --> J

    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#e1f5fe
    style D fill:#e1f5fe
    style E fill:#e1f5fe
    style F fill:#e1f5fe
    style G fill:#f3e5f5
    style H fill:#f3e5f5
    style I fill:#f3e5f5
    style J fill:#f3e5f5
    style K fill:#f3e5f5
    style L fill:#e8f5e8
    style M fill:#e8f5e8
    style N fill:#e8f5e8
    style O fill:#e8f5e8
    style P fill:#fff3e0
    style Q fill:#fff3e0
    style R fill:#fff3e0
    style S fill:#fff3e0
```

## Description

The component architecture shows how different parts of the application interact:

1. **User Interface Components**: All the frontend components that users interact with
2. **Core Services**: Backend services that handle business logic
3. **Data Management**: Components responsible for data ingestion and storage
4. **AI Services**: Components that handle AI/ML functionality for responses and processing