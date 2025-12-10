# System Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend Layer"
        A[Web Browser]
        B[Docusaurus Site]
        C[Chatbot UI]
        D[Selected-Text Hook]
    end

    subgraph "Backend Layer"
        E[FastAPI Server]
        F[RAG Engine]
        G[Document Processing]
        H[Personalization API]
        I[Translation API]
    end

    subgraph "Data Layer"
        J[Qdrant Vector DB]
        K[PostgreSQL DB]
        L[Redis Cache]
    end

    subgraph "AI/ML Layer"
        M[LLM Integration]
        N[Embedding Service]
    end

    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
    E --> H
    E --> I
    F --> J
    F --> M
    G --> J
    G --> N
    E --> K
    E --> L
    M --> N
    N --> J

    style A fill:#e1f5fe
    style B fill:#e1f5fe
    style C fill:#e1f5fe
    style D fill:#e1f5fe
    style E fill:#f3e5f5
    style F fill:#f3e5f5
    style G fill:#f3e5f5
    style H fill:#f3e5f5
    style I fill:#f3e5f5
    style J fill:#e8f5e8
    style K fill:#e8f5e8
    style L fill:#e8f5e8
    style M fill:#fff3e0
    style N fill:#fff3e0
```

## Description

The Physical AI Book system follows a microservices architecture with clear separation of concerns:

1. **Frontend Layer**: Built with Docusaurus, provides the user interface and interactive features like chatbot and text selection hook
2. **Backend Layer**: FastAPI server handles all API requests, with specialized engines for RAG, personalization, and translation
3. **Data Layer**: Qdrant for vector storage, PostgreSQL for relational data, and Redis for caching
4. **AI/ML Layer**: LLM integration for responses and embedding service for document processing