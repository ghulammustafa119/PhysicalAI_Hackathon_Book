# Chatbot Integration Specification

## 1. Overview

The Chatbot Integration provides an intelligent conversational interface that allows users to interact with the PhysicalAI Book content through a floating chat widget. The system includes advanced text selection capabilities that enable users to select content on the page and get contextual assistance. The chatbot leverages AI to provide relevant responses based on selected text, conversation history, and the broader knowledge base.

## 2. System Architecture

### 2.1 Component Structure
```
ChatbotContainer
├── ChatWidget
│   ├── ChatHeader
│   │   ├── Title/Logo
│   │   ├── Status Indicator
│   │   ├── Minimize/Close Buttons
│   │   └── Settings Menu
│   ├── MessageContainer
│   │   ├── MessageList
│   │   │   ├── UserMessage
│   │   │   └── BotMessage
│   │   └── ScrollContainer
│   ├── InputContainer
│   │   ├── MessageInput
│   │   ├── SendButton
│   │   ├── AttachmentButton
│   │   └── QuickReplyButtons
│   └── QuickActions
│       └── Predefined Actions
└── TextSelectionHandler
    └── SelectionOverlay
```

### 2.2 Backend Services
- **Authentication Service**: JWT-based user authentication and session management
- **Chat Service**: Handles conversation logic, message processing, and session management
- **Context Engine**: Processes selected text and provides intelligent context extraction
- **Knowledge Base**: Vector database with semantic search capabilities for RAG system
- **WebSocket Service**: Real-time communication for chat interactions

### 2.3 Data Flow Architecture
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   API Gateway    │    │  Authentication │
│   Client        │◄──►│   & Load         │◄──►│  & Session      │
│                 │    │   Balancer       │    │  Management     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                             │
                             ▼
       ┌─────────────────────────────────────────────────────────┐
       │                    Backend Services                     │
       │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
       │  │   Chat      │  │  Context    │  │   Knowledge     │  │
       │  │   Service   │  │  Engine     │  │   Base          │  │
       │  └─────────────┘  └─────────────┘  └─────────────────┘  │
       │         │               │                   │           │
       │         ▼               ▼                   ▼           │
       │  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
       │  │ Conversation│  │ Metadata    │  │ Vector Database │  │
       │  │ Database    │  │ Database    │  │ (pgvector)      │  │
       │  └─────────────┘  └─────────────┘  └─────────────────┘  │
       └─────────────────────────────────────────────────────────┘
                             │
                             ▼
                   ┌──────────────────┐
                   │  Message Queue   │
                   │   (Redis/RabbitMQ)│
                   └──────────────────┘
```

## 3. Frontend Components

### 3.1 Chat Widget
The chat widget is a floating UI element that provides chat functionality. It supports multiple positioning options:

- **Floating Widget** (Default): Fixed to bottom-right corner of viewport
- **Embedded Widget**: Integrated into content area or sidebar
- **Sidebar Integration**: Right or left sidebar when space permits

### 3.2 Text Selection Handler
The text selection handler detects when users select text on the page and captures relevant metadata. Key features include:

- Detects text selections using `selectionchange` event
- Captures selected text, page URL, and nearest heading
- Implements rate limiting and debounce mechanisms
- Positions chat popup near selected text

### 3.3 Responsive Design
- **Desktop** (≥1024px): 380px width × 520px height with floating position
- **Tablet** (768px-1023px): 340px width × 480px height with optimized touch targets
- **Mobile** (<768px): Bottom sheet covering full width with 70% viewport height

## 4. API Specification

### 4.1 Primary Query Endpoint
- **URL**: `/api/v1/query`
- **Method**: POST
- **Authentication**: Bearer token required

#### Request Schema:
```json
{
  "message": "string (required, 1-2000 chars)",
  "sessionId": "string (required, pattern: ^[a-zA-Z0-9-_]+$)",
  "userId": "string (optional, pattern: ^[a-zA-Z0-9-_]+$)",
  "context": {
    "previousMessages": [
      {
        "role": "user|assistant",
        "content": "string",
        "timestamp": "date-time (optional)"
      }
    ],
    "metadata": "object (optional)"
  },
  "stream": "boolean (default: false)",
  "model": "gpt-4|gpt-3.5-turbo|claude-3|custom-model (default: gpt-4)"
}
```

#### Response Schema:
```json
{
  "id": "string",
  "object": "chat.completion",
  "created": "integer (timestamp)",
  "model": "string",
  "choices": [
    {
      "index": "integer",
      "message": {
        "role": "assistant",
        "content": "string"
      },
      "finish_reason": "stop|length|content_filter|function_call|tool_calls"
    }
  ],
  "usage": {
    "prompt_tokens": "integer",
    "completion_tokens": "integer",
    "total_tokens": "integer"
  },
  "sessionId": "string"
}
```

### 4.2 Additional API Endpoints

#### Chat Service Endpoints
```
POST /api/v1/chat/session
  - Request: { userId: string, preferences?: UserPreferences }
  - Response: { sessionId: string, token: string, config: ChatConfig }

POST /api/v1/chat/message
  - Request: { sessionId: string, message: string, contextId?: string, attachments?: Attachment[] }
  - Response: { messageId: string, response: string, context: ContextData, timestamp: Date }

GET /api/v1/chat/history/{sessionId}
  - Response: { messages: Message[], context: ContextData[] }

DELETE /api/v1/chat/session/{sessionId}
  - Response: { success: boolean }
```

#### Context Service Endpoints
```
POST /api/v1/context/extract
  - Request: { text: string, metadata: SelectionMetadata, pageContext: PageContext }
  - Response: { contextId: string, processedText: string, entities: Entity[], keywords: string[] }

GET /api/v1/context/{contextId}
  - Response: { context: SelectedTextMetadata, content: string, relatedContext: RelatedContext[] }

POST /api/v1/context/query
  - Request: { query: string, contextId?: string, limit?: number }
  - Response: { results: KnowledgeResult[], context: ContextRelevance[] }
```

## 5. Selected Text Hook Feature

### 5.1 User Stories
- **Text Selection Detection**: User selects text and system automatically detects selection
- **Contextual Metadata Capture**: System captures relevant metadata (selected text, page URL, heading)
- **Auto-Popup Experience**: Chatbot interface appears near selected text automatically
- **Performance Optimization**: Text selection hook works efficiently without degrading page performance

### 5.2 Functional Requirements
- **Text Selection Detection**: System detects text selection using `selectionchange` event, handles different selection types (single-click, double-click, drag), and captures selected text content
- **Metadata Structure**: Captures selected text (max 1000 chars), page URL, nearest heading, selection coordinates, DOM element type, and character offsets
- **Auto-Popup Rules**: Displays chatbot interface within 200ms of selection, positions near selected text, enforces minimum 3-character selection, hides on click-outside or Escape key
- **Rate Limiting**: Implements 250ms debounce period, limits to 1 trigger per 500ms, aggregates multiple quick selections

### 5.3 Technical Specifications
- **Event Handling**: Uses `selectionchange` event with `mouseup`/`keyup` fallbacks
- **DOM Traversal**: Uses `window.getSelection()` with `anchorNode`, `focusNode` for precise selection details
- **Performance**: Implements `requestAnimationFrame`, passive event listeners, and CSS containment properties
- **Architecture**: Singleton SelectionHookManager with MetadataExtractor, PopupController, and RateLimiter modules

## 6. Implementation Plan

### 6.1 Phase 1: Foundation and Setup (Week 1)
- Initialize React project with TypeScript
- Set up backend API with FastAPI
- Configure PostgreSQL with pgvector
- Create basic floating chat widget component
- Establish project structure and shared types

### 6.2 Phase 2: Backend Services (Week 2-3)
- Implement JWT-based authentication system
- Create database schemas for conversations and messages
- Build context engine with NLP processing
- Integrate knowledge base with vector database
- Set up WebSocket real-time communication

### 6.3 Phase 3: Frontend Components (Week 3-4)
- Enhance chat widget with message history and typing indicators
- Implement text selection handler with metadata capture
- Create responsive design for all screen sizes
- Add accessibility features and keyboard navigation

### 6.4 Phase 4: Advanced Features (Week 4-5)
- Implement full metadata processing and PII detection
- Add performance optimizations (virtual scrolling, caching)
- Complete accessibility compliance
- Add real-time features and notifications

### 6.5 Phase 5: Testing and Deployment (Week 5-6)
- Comprehensive unit and integration testing
- Security implementation and vulnerability scanning
- Performance testing and optimization
- Production deployment and monitoring setup

## 7. Technical Stack

### 7.1 Frontend
- **Framework**: React 18+ with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: Zustand or Context API
- **WebSocket**: Socket.io-client
- **UI Components**: Headless UI or Radix UI

### 7.2 Backend
- **Framework**: FastAPI (Python)
- **Database**: PostgreSQL with pgvector
- **Message Queue**: Redis
- **NLP**: spaCy, transformers, or OpenAI API
- **Authentication**: JWT with refresh tokens

### 7.3 Infrastructure
- **Containerization**: Docker
- **Orchestration**: Kubernetes or Docker Compose
- **CDN**: For static assets
- **Monitoring**: Prometheus + Grafana

## 8. Performance Requirements

### 8.1 Response Time
- API response time: 95% of requests within 1 second
- Text selection detection: ≤30ms average
- Metadata capture: ≤50ms average
- Popup display: ≤150ms average

### 8.2 Resource Usage
- Memory footprint: ≤1MB during normal operation
- CPU usage increase: ≤3% during normal browsing
- Bundle size: <200KB
- System uptime: >99%

### 8.3 Scalability
- Support up to 1000 concurrent connections
- Handle pages with up to 10,000 DOM nodes efficiently
- Maintain performance during high-frequency selection events (>5/second)

## 9. Security Considerations

### 9.1 Data Privacy
- Selected text not stored persistently without consent
- Data retention policies implemented
- Secure transmission of selected text data

### 9.2 Input Validation
- Sanitize all captured text before processing
- Validate and escape all metadata before DOM use
- Rate limiting to prevent abuse

### 9.3 Authentication
- JWT token validation for all API endpoints
- Session management with proper expiration
- Content filtering for inappropriate content

## 10. Acceptance Criteria

### 10.1 Core Functionality
- [ ] Chat widget renders and functions across all device sizes
- [ ] Text selection captures and processes metadata properly
- [ ] Backend services handle conversation flow as specified
- [ ] Responsive design follows defined breakpoints and layouts
- [ ] All API endpoints are implemented and tested

### 10.2 User Experience
- [ ] 90%+ user satisfaction score
- [ ] <3 second initial load time
- [ ] Accessible to users with disabilities (WCAG AA compliance)
- [ ] Works on all major browsers (Chrome 80+, Firefox 75+, Safari 13+, Edge 80+)

### 10.3 Performance
- [ ] 95%+ API success rate
- [ ] <1 second response time for messages
- [ ] <500ms context processing time
- [ ] 99% uptime for chat service
- [ ] All interactions smooth at 60fps

## 11. Out of Scope
- Automatic translation of selected text
- Image selection and processing
- Cross-tab synchronization of selections
- Offline processing of selections
- Automatic content generation without user interaction