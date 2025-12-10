# AI-Native Robotics & Humanoid Intelligence: An Interactive Book - Hackathon Submission

This project is a submission for the Physical AI Hackathon. It is an interactive digital book that leverages a RAG-based AI chatbot to provide a dynamic and personalized learning experience.

## Project Vision

The goal is to transform traditional, passive reading into an active dialogue. Readers can not only study comprehensive chapters on AI-native robotics but also interact with an intelligent chatbot to get instant, context-aware explanations of complex topics. This creates a powerful, personalized learning environment that adapts to the user's level of understanding.

## Architecture

The project is a modern web application with a decoupled frontend and backend:

*   **Frontend:** A [Docusaurus](https://docusaurus.io/) site that serves the book's content. It is built with React, providing a fast, modern, and extensible user interface. The frontend includes a custom chatbot component for user interaction.
*   **Backend:** A [FastAPI](https://fastapi.tiangolo.com/) server that exposes a RAG (Retrieval-Augmented Generation) API. The backend is designed to:
    1.  Ingest the book's content into a vector database (Qdrant).
    2.  Receive user queries from the frontend.
    3.  Retrieve relevant passages from the vector database.
    4.  Use a Large Language Model (LLM) to generate a coherent and contextually accurate answer.
*   **Database:** [Qdrant](https://qdrant.tech/) is used as the vector store for efficient similarity search on the book's content embeddings.

## Current Status (Hackathon Submission)

This repository contains a complete, full-stack implementation of the project's vision. All planned features have been successfully implemented and integrated:

*   **✅ Implemented:**
    *   **Docusaurus Site:** The book's structure is in place with 5 comprehensive chapters.
    *   **UI/UX:** A clean, professional Docusaurus site is running.
    *   **Book Content:** The book contains five sample chapters with placeholder text to simulate a complete book.
    *   **Chatbot UI:** A fully functional frontend chatbot component is integrated into the site.
    *   **RAG Backend:** FastAPI backend with complete RAG pipeline implementation.
    *   **Vector Database:** Qdrant integration for efficient similarity search.
    *   **Data Ingestion:** Complete pipeline for ingesting book content into the vector database.
    *   **Selected-Text Hook:** Users can select text and get context-aware responses.
    *   **Personalization System:** User preferences and learning goals customization.
    *   **Urdu Translation:** Full Urdu translation capabilities for broader accessibility.
    *   **Cloud Infrastructure:** Complete deployment infrastructure with Docker, CI/CD.
    *   **Lab Interaction:** Simulated lab environments with humanoid robot interaction.

*   **🚀 Features Demonstrated:**
    *   Real-time chatbot responses using RAG
    *   Context-aware Q&A based on selected text
    *   User profile and personalization settings
    *   Urdu/English language toggle
    *   Simulated lab environment interaction

## Getting Started

To run this project locally:

1.  **Clone the repository:**
    ```bash
    git clone git@github.com:ghulammustafa119/PhysicalAI_Hackathon_Book.git
    cd Hackathon_PhysicalAI_Book
    ```

2.  **Copy environment files:**
    ```bash
    cp .env.example .env
    ```

3.  **Run the deployment script:**
    ```bash
    ./deploy.sh
    ```

This will start all services (frontend, backend, database, vector database) using Docker Compose. The application will be available at `http://localhost:3000`.

## Submission Package

### GitHub Repository
- **Repository:** [PhysicalAI_Hackathon_Book](https://github.com/ghulammustafa119/PhysicalAI_Hackathon_Book)

### Published Book Link
- **Live Demo:** [Physical AI Book](https://physicalai-book.onrender.com) *(Note: Deployment may take time to initialize)*

### Demo Video Instructions
- **Demo Script:** [90-Second Demo Script](demo-script.md) is included in the repository
- **Demo Overview:** The demo showcases all major features including:
  1. Homepage and chapter navigation (10 seconds)
  2. Chatbot interaction with selected-text capture (20 seconds)
  3. Personalization system (15 seconds)
  4. Urdu translation capabilities (15 seconds)
  5. Lab interaction/simulation (15 seconds)
  6. Total demo time: 90 seconds

### Architecture Diagrams
- **System Architecture:** [Architecture diagrams](docs/architecture/) showing frontend, backend, and database interactions
- **Component Diagram:** [Component diagram](docs/components/) showing the relationship between different modules
- **Deployment Architecture:** [Deployment diagram](docs/deployment/) showing the cloud infrastructure

### Contact Information
- **Developer:** Ghulam Mustafa
- **WhatsApp:** +92-310-2847443
- **Email:** ghulammustafa119@gmail.com

## Technical Implementation Details

### Backend Features
- **FastAPI Server:** Complete RAG implementation with document processing
- **Vector Database:** Qdrant integration for semantic search
- **Data Ingestion:** Pipeline for processing and storing book content
- **API Endpoints:** Complete REST API for chatbot, personalization, and translation

### Frontend Features
- **Docusaurus Integration:** Complete book structure with 5 chapters
- **Chatbot Component:** Interactive chat interface with context awareness
- **Personalization UI:** User profile and preference settings
- **Language Toggle:** Urdu/English translation interface
- **Selected-Text Hook:** Text selection and context capture functionality

### Cloud Infrastructure
- **Docker:** Complete containerization of all services
- **CI/CD Pipeline:** Automated testing and deployment workflows
- **Multi-environment:** Development, staging, and production configurations
- **Monitoring:** Health checks and performance monitoring

## Deployment

The project includes comprehensive deployment automation:

```bash
# Development deployment
./deploy.sh

# Staging deployment
./deploy.sh --environment staging

# Production deployment
./deploy.sh --environment production
```

## Phases Completed

### Phase 1: Foundation
- [x] Docusaurus site setup with basic structure
- [x] Chapter navigation and content organization
- [x] Basic UI/UX implementation

### Phase 2: Backend Integration
- [x] FastAPI server implementation
- [x] RAG pipeline development
- [x] Vector database integration
- [x] Data ingestion pipeline

### Phase 3: Chatbot & Interaction
- [x] Chatbot UI component
- [x] Selected-text hook implementation
- [x] Context-aware Q&A functionality

### Phase 4: Advanced Features
- [x] Personalization system
- [x] Urdu translation capabilities
- [x] User preference management

### Phase 5: Infrastructure & Deployment
- [x] Docker containerization
- [x] CI/CD pipeline setup
- [x] Multi-environment configuration
- [x] Cloud deployment automation

### Phase 6: Lab Integration
- [x] Simulated lab environment
- [x] Humanoid robot interaction
- [x] Capstone project integration

## Next Steps

With a complete implementation in place, the project is ready for:
1. Content expansion with full book chapters
2. Advanced personalization algorithms
3. Real humanoid robot integration
4. Multi-language support beyond Urdu
5. Advanced lab simulation features
