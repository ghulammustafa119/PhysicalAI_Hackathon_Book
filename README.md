**AI-Native Robotics & Humanoid Intelligence Interactive Learning Platform**
The Physical AI Hackathon. It is an interactive digital book that leverages a RAG-based AI chatbot to provide a dynamic and personalized learning experience on AI-native robotics and humanoid intelligence.
---

## 🧠 Project Overview

The **PhysicalAI Book** is a full-stack web application featuring:

- **Frontend**: Docusaurus-based interactive book with AI chatbot integration
- **Backend**: FastAPI server with RAG (Retrieval-Augmented Generation) pipeline
- **Database**: Qdrant vector database for semantic search and content retrieval
- **AI Integration**: Context-aware chatbot for personalized learning
- **Multilingual Support**: Urdu/English translation capabilities
- **Interactive Features**: Text selection hooks, personalization system, lab simulations
---

## 🏗️ Architecture

The project follows a modern, decoupled architecture:

```
PhysicalAI_Hackathon_Book/
├── frontend/          # Docusaurus-based frontend (React)
│   ├── docs/          # Book content (intro, chapters 1-12, parts 1-3)
│   ├── src/           # Custom components, hooks, services
│   ├── components/    # Chatbot, UI components
│   └── pages/         # Static pages
├── backend/           # FastAPI backend
│   ├── api/           # API endpoints
│   ├── config/        # Configuration including Neon PostgreSQL settings
│   ├── models/        # Data models
│   ├── services/      # RAG pipeline, data ingestion
│   └── schemas/       # Pydantic schemas
├── .specify/          # Spec-driven development artifacts
├── specs/             # Feature specifications
└── history/           # Prompt history records and ADRs
```

### Tech Stack
| Layer | Technologies |
|-------|-------------|
| **Frontend** | Docusaurus 3, React 19, TypeScript, CSS |
| **Backend** | FastAPI, Python 3.11+, Pydantic |
| **Database** | Qdrant (vector DB), Neon PostgreSQL (with Alembic migrations) |
| **AI/ML** | RAG pipeline, semantic search |
| **Deployment** | Docker, Docker Compose, CI/CD |

---

## ✨ Key Features

- **📚 Interactive Digital Book**: 12 comprehensive chapters across multiple parts
  - Introduction to Physical AI
  - Chapter 1-12: Core concepts and implementations
  - Part 1-3: Progressive learning modules

- **🤖 AI Chatbot Integration**:
  - RAG-based Q&A system
  - Context-aware responses
  - Text selection hooks for instant explanations

- **🌍 Multilingual Support**:
  - English and Urdu language options
  - Dynamic translation capabilities

- **🎯 Personalization System**:
  - User preference management
  - Learning goal customization
  - Adaptive content delivery

- **🧪 Lab Simulation**:
  - Interactive humanoid robot environments
  - Hands-on learning experiences

- **🔄 Full RAG Pipeline**:
  - Content ingestion into vector database
  - Semantic similarity search
  - Context-aware response generation

---

## 🚀 Quick Start

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/ghulammustafa119/PhysicalAI_Hackathon_Book.git
cd PhysicalAI_Hackathon_Book
```

### 2. Set Up Environment
```bash
# Copy environment files
cp .env.example .env
cp backend/.env.example backend/.env
```

### 3. Configure Neon PostgreSQL
The project uses Neon PostgreSQL for cloud-hosted database services. To configure:

1. Create a Neon PostgreSQL account at [neon.tech](https://neon.tech)
2. Create a new project in Neon
3. Copy the connection string from your Neon dashboard
4. Update the `DATABASE_URL` in `backend/.env`:
   ```bash
   DATABASE_URL=postgresql://username:password@ep-xxx.us-east-1.aws.neon.tech/dbname?sslmode=require
   ```

### 4. Deploy Using the Automation Script
```bash
# For development (default)
./deploy.sh

# For staging
./deploy.sh --environment staging

# For production
./deploy.sh --environment production

# Force rebuild
./deploy.sh --force-rebuild
```

### 5. Manual Development Setup
```bash
# Terminal 1: Start backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn src.api.main:app --reload --port 8000

# Terminal 2: Start frontend
cd frontend
npm install
npm run start
```

### 6. Access the Application
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Backend Docs**: http://localhost:8000/docs

---

## 📚 Book Content Structure

### Documentation Structure
The book is organized into multiple comprehensive sections:

- **Main Concepts (Chapters 1-12)**: Theoretical foundations, conceptual understanding, and broader perspectives on AI-native humanoid robotics
- **Part 1: Foundations**: Introduction to Physical AI, theoretical concepts, and foundational principles
- **Part 2: ROS 2 and Robotic Control**: Practical implementation with ROS 2, Python, and robotic systems
- **Part 3: Advanced Applications**: Advanced Physical AI applications and research platforms

### Current Chapters
- **Introduction**: Overview of Physical AI concepts
- **Chapters 1-5**: Theoretical foundations of AI-native humanoid robotics
- **Part 1**: Foundations of Physical AI and embodied intelligence
- **Part 2**: ROS 2 architecture, robotic control, and implementation
- **Part 3**: Advanced applications and research platforms

### Content Features
- Interactive documentation
- Code examples and implementations
- Theoretical and practical knowledge
- Progressive difficulty levels

---

## 🛠️ Development Workflow

### Frontend Development
```bash
cd frontend
npm start              # Development server
npm run build          # Production build
npm run serve          # Serve production build
```

### Backend Development
```bash
cd backend
# Activate virtual environment
source venv/bin/activate
# Install dependencies
pip install -r requirements.txt
# Run tests
python -m pytest tests/
# Run development server
uvicorn src.api.main:app --reload
```

### Running Tests
```bash
# Frontend tests
cd frontend && npm test

# Backend tests
cd backend && python -m pytest tests/

# All tests via deployment script
./deploy.sh --skip-tests=false
```

---

## 🚢 Deployment

### Environment Support
- **Development**: Local development with hot reload
- **Staging**: Pre-production testing environment
- **Production**: Live deployment with optimized settings

### Deployment Commands
```bash
# Development deployment
./deploy.sh --environment development

# Staging deployment
./deploy.sh --environment staging

# Production deployment
./deploy.sh --environment production
```

### Docker Configuration
- Multi-container setup with Nginx reverse proxy
- Health checks and auto-restart policies
- Environment-specific configurations
- Automated data ingestion pipeline
- Neon PostgreSQL connection pooling and SSL configuration

---

## 🧪 Testing & Quality Assurance

The project includes comprehensive testing:

- **Backend**: PyTest with coverage reporting
- **Frontend**: Jest with React Testing Library
- **Integration**: End-to-end tests via deployment script
- **Health Checks**: Built-in service monitoring

Run all tests:
```bash
./deploy.sh --skip-tests=false
```

---

## 📁 Project Structure Details

### Frontend Components
- **Chatbot Interface**: Interactive AI conversation component
- **Text Selection Hook**: Context capture from book content
- **Personalization UI**: User settings and preferences
- **Language Toggle**: Urdu/English translation interface
- **Lab Simulation**: Interactive robot environments

### Backend Services
- **RAG Pipeline**: Content retrieval and generation
- **Data Ingestion**: Book content processing and storage
- **Vector Database**: Qdrant integration for semantic search
- **Neon PostgreSQL**: Cloud-hosted PostgreSQL with connection pooling
- **Authentication**: User management and preferences
- **Translation Service**: Multilingual content delivery

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`./deploy.sh --skip-tests=false`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Support & Contact

- **Developer**: Ghulam Mustafa
- **Email**: ghulammustafa119@gmail.com
- **WhatsApp**: +92 315-2628009
- **GitHub**: [@ghulammustafa119](https://github.com/ghulammustafa119)

---

## 🏆 Hackathon Submission

This project was created for the **Physical AI Hackathon** and includes:

- ✅ Complete full-stack implementation
- ✅ Interactive AI chatbot with RAG
- ✅ 12 comprehensive book chapters
- ✅ Multilingual support (Urdu/English)
- ✅ Personalization system
- ✅ Lab simulation environments
- ✅ Docker-based deployment
- ✅ CI/CD pipeline
- ✅ Complete documentation

### Live Demo
- **Published Book**: https://physicalai-book.onrender.com

### Demo Video
- **90-Second Demo Script**: [demo-script.md](demo-script.md)