# Chatbot UI Specification

## Overview
This document specifies the UI components and behavior for the Chatbot interface that will be integrated into the PhysicalAI Book website. The chatbot will provide users with an interactive way to ask questions about physical AI concepts and receive contextual responses.

## System Components

### 1. Frontend Components
- **Chat Widget**: Floating or embedded UI element that provides chat functionality
- **Text Selection Handler**: Captures and processes selected text from the main content
- **Message Display**: Shows conversation history and bot responses
- **Input Interface**: Text input area with optional voice input and quick actions

### 2. Backend Services
- **Chat Service**: Handles conversation logic and message processing
- **Context Engine**: Processes selected text and provides relevant context
- **Knowledge Base**: Stores and retrieves information for bot responses
- **Authentication Service**: Manages user sessions and permissions

## React Widget Architecture

### Component Structure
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

### Widget Placement Options

#### 1. Floating Widget (Default)
- **Position**: Fixed to bottom-right corner of viewport
- **Behavior**: Stays visible during scroll
- **Visibility**: Toggle with floating action button
- **Z-index**: 9999 to ensure visibility above all content

#### 2. Embedded Widget
- **Position**: Integrated into content area or sidebar
- **Behavior**: Part of page flow, scrolls with content
- **Context**: Appears near relevant content sections
- **Responsiveness**: Converts to floating on smaller screens

#### 3. Sidebar Integration
- **Position**: Right or left sidebar when space permits
- **Behavior**: Collapsible to icon-only mode
- **Context**: Always visible during content consumption
- **Screen Requirements**: Minimum 1200px viewport width

### Layout Specifications

#### Desktop Layout (≥1024px)
- **Floating Widget Dimensions**: 380px width × 520px height
- **Maximized Dimensions**: 450px width × 650px height
- **Trigger Button**: 60px diameter circular button
- **Spacing**: 20px margin from viewport edges
- **Shadow**: 0 10px 25px rgba(0,0,0,0.15) for depth
- **Border Radius**: 16px for modern appearance

#### Tablet Layout (768px - 1023px)
- **Floating Widget Dimensions**: 340px width × 480px height
- **Trigger Button**: 55px diameter
- **Spacing**: 15px margin from viewport edges
- **Adaptation**: Reduced padding and font sizes

#### Mobile Layout (<768px)
- **Widget Position**: Full-width bottom sheet
- **Height**: 70% of viewport height (max 600px)
- **Trigger Button**: 50px diameter, positioned 15px from edge
- **Gesture Support**: Swipe to expand/collapse

### Visual Design Specifications

#### Color Scheme
- **Primary Background**: #FFFFFF (light) / #1F2937 (dark)
- **Header Background**: #F9FAFB (light) / #111827 (dark)
- **Input Background**: #FFFFFF (light) / #374151 (dark)
- **Accent Color**: #3B82F6 (primary blue)
- **User Message**: #DBEAFE (light) / #1E3A8A (dark)
- **Bot Message**: #F3F4F6 (light) / #374151 (dark)

#### Typography
- **Header**: 16px, 600 weight, Inter font
- **Messages**: 14px, 400 weight, Inter font
- **Input Placeholder**: 14px, 400 weight, 40% opacity
- **Timestamps**: 12px, 400 weight, 50% opacity

#### Spacing & Padding
- **Message Padding**: 12px horizontal, 8px vertical
- **Input Container**: 16px padding
- **Header Padding**: 12px horizontal, 8px vertical
- **Message Gap**: 12px between consecutive messages
- **Border Radius**: 12px for message bubbles

### Animation & Transitions
- **Open/Close**: 0.3s ease-in-out slide animation
- **Message Entry**: 0.2s fade-in with stagger effect
- **Loading States**: Smooth opacity transitions
- **Hover Effects**: 0.2s transform scale for buttons
- **Focus States**: 2px outline with 0.2s transition

### Accessibility Features
- **Focus Management**: Clear focus indicators for keyboard navigation
- **ARIA Labels**: Proper labeling for all interactive elements
- **Screen Reader Support**: Announce new messages and state changes
- **Keyboard Navigation**: Tab order and shortcut keys (ESC to close)
- **Reduced Motion**: Respects user's reduced motion preferences
- **Contrast Ratios**: WCAG AA compliance for text and UI elements

### Integration Points
- **Content Injection**: Widget can be injected via script tag
- **CSS Isolation**: Scoped styles to prevent conflicts
- **Event Listeners**: Custom events for integration with host application
- **Theme Adaptation**: Automatic dark/light mode detection
- **Customization API**: Configurable options via JavaScript object

## Component Props and States

### ChatWidget Component

#### Props Interface
```typescript
interface ChatWidgetProps {
  // Configuration options
  initialOpen?: boolean;                // Whether widget starts open
  position?: 'floating' | 'embedded' | 'sidebar'; // Widget positioning
  theme?: 'light' | 'dark' | 'auto';   // Theme preference
  userId?: string;                     // User identifier for session
  sessionId?: string;                  // Existing session identifier
  placeholder?: string;                // Input placeholder text
  title?: string;                      // Widget header title
  showAvatar?: boolean;                // Show/hide bot avatar
  botAvatar?: string;                  // Custom bot avatar URL
  userAvatar?: string;                 // Custom user avatar URL

  // Feature toggles
  enableAttachments?: boolean;         // Allow file attachments
  enableVoiceInput?: boolean;          // Enable voice input
  enableQuickReplies?: boolean;        // Show quick reply buttons
  enableTypingIndicator?: boolean;     // Show typing indicators
  enableMessageTimestamps?: boolean;   // Show message timestamps
  enableHistory?: boolean;             // Maintain conversation history

  // Callbacks
  onMessageSend?: (message: Message) => void;     // Called when message sent
  onMessageReceive?: (message: Message) => void;  // Called when message received
  onSessionStart?: (sessionId: string) => void;   // Called when session starts
  onSessionEnd?: () => void;                       // Called when session ends
  onError?: (error: Error) => void;               // Called when error occurs

  // Styling overrides
  className?: string;                  // Additional CSS classes
  style?: React.CSSProperties;         // Inline styles
  customColors?: CustomColors;         // Brand color overrides
}

interface CustomColors {
  primary: string;                     // Primary accent color
  secondary: string;                   // Secondary color
  userBubble: string;                  // User message bubble color
  botBubble: string;                   // Bot message bubble color
  headerBg: string;                    // Header background
  inputBg: string;                     // Input area background
}
```

#### State Interface
```typescript
interface ChatWidgetState {
  // Visibility and UI states
  isOpen: boolean;                     // Whether widget is visible/open
  isMinimized: boolean;                // Whether widget is minimized
  isFullscreen: boolean;               // Whether in fullscreen mode
  isTyping: boolean;                   // Whether bot is currently typing

  // Message and conversation states
  messages: Message[];                 // Array of conversation messages
  currentInput: string;                // Current input text
  isLoading: boolean;                  // Whether loading response
  sessionId: string | null;            // Current session identifier
  unreadCount: number;                 // Number of unread messages

  // Context and selection states
  selectedText: string | null;         // Currently selected text
  contextData: ContextData | null;     // Context associated with selection
  selectionRect: DOMRect | null;       // Position of text selection
  isProcessingSelection: boolean;      // Whether processing selection

  // Connection states
  isConnected: boolean;                // WebSocket connection status
  connectionError: string | null;      // Any connection errors
  reconnectAttempts: number;           // Number of reconnection attempts

  // UI interaction states
  isDragging: boolean;                 // Whether widget is being dragged
  dragPosition: { x: number; y: number }; // Current drag position
  isResizing: boolean;                 // Whether widget is being resized
  windowSize: { width: number; height: number }; // Current widget dimensions
}

interface Message {
  id: string;                          // Unique message identifier
  text: string;                        // Message content
  sender: 'user' | 'bot';              // Who sent the message
  timestamp: Date;                     // When message was sent
  status: 'sent' | 'delivered' | 'read' | 'error'; // Delivery status
  attachments?: Attachment[];          // Optional attachments
  contextId?: string;                  // Associated context identifier
  parentId?: string;                   // Parent message if replying
}

interface Attachment {
  id: string;                          // Attachment identifier
  type: 'image' | 'document' | 'audio' | 'video' | 'other'; // Type
  name: string;                        // Display name
  url: string;                         // Download/view URL
  size: number;                        // File size in bytes
  previewUrl?: string;                 // Preview/thumbnail URL
}

interface ContextData {
  id: string;                          // Context identifier
  type: 'selection' | 'page' | 'custom'; // Type of context
  content: string;                     // Context content
  metadata: SelectedTextMetadata;      // Detailed metadata
  timestamp: Date;                     // When context was captured
}
```

### TextSelectionHandler Component

#### Props Interface
```typescript
interface TextSelectionHandlerProps {
  enabled?: boolean;                   // Whether selection handling is active
  triggerOnSelect?: boolean;           // Automatically trigger chat on selection
  minSelectionLength?: number;         // Minimum text length to process
  maxSelectionLength?: number;         // Maximum text length allowed
  allowedElements?: string[];          // HTML elements to allow selection from
  excludeElements?: string[];          // HTML elements to exclude from selection
  debounceMs?: number;                 // Debounce delay for processing

  // Callbacks
  onTextSelected?: (data: SelectionData) => void;   // Called when text selected
  onSelectionCleared?: () => void;                  // Called when selection cleared
  onContextMenu?: (event: MouseEvent) => void;      // Called on context menu
  onError?: (error: Error) => void;                 // Called on error
}

interface SelectionData {
  text: string;                        // Selected text content
  range: Range;                        // DOM range object
  rect: DOMRect;                       // Bounding rectangle
  element: HTMLElement;                // Element containing selection
  context: SelectionContext;           // Additional context data
}
```

#### State Interface
```typescript
interface TextSelectionHandlerState {
  // Selection states
  selectedText: string | null;         // Currently selected text
  selectionRange: Range | null;        // Current selection range
  selectionRect: DOMRect | null;       // Bounding rectangle of selection
  isProcessing: boolean;               // Whether selection is being processed
  lastSelectionTime: Date | null;      // When last selection occurred

  // Context states
  contextMetadata: SelectedTextMetadata | null; // Metadata for current selection
  contextId: string | null;            // Identifier for context in backend
  contextExpiry: Date | null;          // When context expires

  // UI states
  showContextMenu: boolean;            // Whether context menu is visible
  contextMenuPosition: { x: number; y: number } | null; // Context menu position
  highlightElements: HTMLElement[];    // Elements currently highlighted
  isHighlighting: boolean;             // Whether highlighting is active
}

interface SelectionContext {
  url: string;                         // Current page URL
  title: string;                       // Page title
  elementPath: string;                 // CSS selector path to element
  elementType: string;                 // Type of HTML element
  section: string;                     // Section of page
  chapter?: string;                    // Chapter if applicable
  contentType: 'text' | 'code' | 'quote' | 'list' | 'heading'; // Content type
  readingTime?: number;                // Estimated reading time
}
```

### MessageInput Component

#### Props Interface
```typescript
interface MessageInputProps {
  value: string;                       // Current input value
  onChange: (value: string) => void;   // Called when input changes
  onSend: (message: string) => void;   // Called when message sent
  disabled?: boolean;                  // Whether input is disabled
  placeholder?: string;                // Input placeholder text
  autoFocus?: boolean;                // Whether to auto-focus input
  maxLength?: number;                  // Maximum character limit
  enableAttachments?: boolean;         // Allow file attachments
  enableVoiceInput?: boolean;          // Enable voice input
  quickSuggestions?: string[];         // Quick reply suggestions

  // Callbacks
  onAttach?: () => void;               // Called when attach button clicked
  onVoiceInput?: () => void;           // Called when voice input activated
  onKeyDown?: (event: React.KeyboardEvent) => void; // Key down handler
  onPaste?: (event: React.ClipboardEvent) => void;  // Paste handler
}

interface MessageInputState {
  inputValue: string;                  // Current input value
  isSending: boolean;                  // Whether message is being sent
  attachmentPreview: AttachmentPreview | null; // Preview of attached file
  isRecording: boolean;                // Whether voice recording active
  recordingTime: number;               // Voice recording duration
  showQuickSuggestions: boolean;       // Whether to show quick suggestions
}
```

### MessageList Component

#### Props Interface
```typescript
interface MessageListProps {
  messages: Message[];                 // Array of messages to display
  currentUser?: string;                // Identifier for current user
  enableTimestamps?: boolean;          // Show message timestamps
  enableAvatars?: boolean;             // Show user avatars
  onMessageClick?: (message: Message) => void; // Called when message clicked
  onMessageContextMenu?: (message: Message, event: MouseEvent) => void; // Context menu
  scrollToBottom?: boolean;            // Auto-scroll to newest messages
  className?: string;                  // Additional CSS classes
}

interface MessageListState {
  messages: Message[];                 // Messages to display
  isLoadingMore: boolean;              // Whether loading older messages
  hasMoreMessages: boolean;            // Whether more messages exist
  scrollTop: number;                   // Current scroll position
  unreadMarker: string | null;         // ID of first unread message
}
```

### Shared Utility Types

```typescript
interface Size {
  width: number;
  height: number;
}

interface Position {
  x: number;
  y: number;
}

interface Dimensions extends Size, Position {}

interface WindowSize {
  innerWidth: number;
  innerHeight: number;
  outerWidth: number;
  outerHeight: number;
}

// Event handlers with proper typing
type EventHandler<T = Element> = (event: React.SyntheticEvent<T>) => void;
type MouseEventHandler<T = Element> = (event: React.MouseEvent<T>) => void;
type KeyboardEventHandler<T = Element> = (event: React.KeyboardEvent<T>) => void;
type FocusEventHandler<T = Element> = (event: React.FocusEvent<T>) => void;
```

## Backend Integration Flow

### 1. System Architecture Overview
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

### 2. Initialization Flow
```
Client App → API Gateway → Authentication Service → Session Creation → Return Session Token
     ↓            ↓              ↓                    ↓
  Load Config  Validate      Create Session      Store Session Data
  & Theme      Token         Store Session       Return Session ID
```

**Detailed Steps:**
1. Client requests initial configuration and authentication
2. API Gateway validates authentication token
3. Authentication service creates session and stores in Redis
4. Session data includes user preferences, chat history, and context
5. Response includes session token, configuration, and initial context

### 3. Text Selection Processing Flow
```
Text Selected → Extract Context → Validate & Sanitize → Context Engine → Process & Store → Return Context ID
     ↓              ↓                  ↓                   ↓              ↓              ↓
  Capture      Extract Metadata    Check Permissions   Analyze Text   Store in DB   Generate Response
  Position     & Content           & Length            Extract        Return ID     with Context ID
```

**Detailed Steps:**
1. Frontend captures selected text with metadata (position, element, page context)
2. Context engine receives text and metadata
3. Text is validated for length (max 5000 characters) and sanitized
4. NLP processing extracts entities, keywords, and sentiment
5. Context is stored in metadata database with unique ID
6. Context ID is returned to frontend for association with conversation

### 4. Message Processing Flow
```
User Input → Validate & Sanitize → Add to Conversation → Context Retrieval → NLP Processing → Knowledge Base Query → Response Generation → Return Response
     ↓              ↓                    ↓                    ↓                   ↓                  ↓                   ↓                 ↓
  Receive      Sanitize Input    Store in Queue      Fetch Context      Analyze Intent      Query Vectors      Generate Text    Send to Client
  Message      & Validate        for Processing      & Metadata          & Entities         & RAG System       & Format         & Update UI
```

**Detailed Steps:**
1. API Gateway receives message and validates session token
2. Input is sanitized and validated against content policies
3. Message is queued for processing in message queue
4. Context engine retrieves associated context and user history
5. NLP service analyzes intent, entities, and sentiment
6. Knowledge base service performs semantic search using vector embeddings
7. Response generator combines context, knowledge base results, and conversation history
8. Response is formatted and sent back to client via WebSocket

### 5. API Endpoints Specification

#### Chat Service Endpoints
```
POST /api/v1/chat/session
  - Headers: Authorization: Bearer <token>
  - Request: { userId: string, preferences?: UserPreferences }
  - Response: { sessionId: string, token: string, config: ChatConfig }
  - Auth: JWT required
  - Rate Limit: 5 requests/minute per user

POST /api/v1/chat/message
  - Headers: Authorization: Bearer <token>
  - Request: { sessionId: string, message: string, contextId?: string, attachments?: Attachment[] }
  - Response: { messageId: string, response: string, context: ContextData, timestamp: Date }
  - Auth: Session token required
  - Rate Limit: 10 messages/minute per session

GET /api/v1/chat/history/{sessionId}
  - Headers: Authorization: Bearer <token>
  - Response: { messages: Message[], context: ContextData[] }
  - Auth: Session owner only
  - Rate Limit: 30 requests/hour per user

DELETE /api/v1/chat/session/{sessionId}
  - Headers: Authorization: Bearer <token>
  - Response: { success: boolean }
  - Auth: Session owner or admin
  - Rate Limit: 60 requests/hour per user
```

#### Context Service Endpoints
```
POST /api/v1/context/extract
  - Headers: Authorization: Bearer <token>
  - Request: { text: string, metadata: SelectionMetadata, pageContext: PageContext }
  - Response: { contextId: string, processedText: string, entities: Entity[], keywords: string[] }
  - Auth: JWT required
  - Rate Limit: 20 requests/minute per user
  - Text Limit: Max 5000 characters

GET /api/v1/context/{contextId}
  - Headers: Authorization: Bearer <token>
  - Response: { context: SelectedTextMetadata, content: string, relatedContext: RelatedContext[] }
  - Auth: Context owner only
  - Rate Limit: 60 requests/hour per user

POST /api/v1/context/query
  - Headers: Authorization: Bearer <token>
  - Request: { query: string, contextId?: string, limit?: number }
  - Response: { results: KnowledgeResult[], context: ContextRelevance[] }
  - Auth: JWT required
  - Rate Limit: 15 requests/minute per user
```

#### Knowledge Base Endpoints
```
GET /api/v1/knowledge/search
  - Headers: Authorization: Bearer <token>
  - Query: q={query}&contextId={contextId}&limit={limit}
  - Response: { results: KnowledgeResult[], sources: SourceInfo[], confidence: number }
  - Auth: JWT required
  - Rate Limit: 25 requests/minute per user

POST /api/v1/knowledge/feedback
  - Headers: Authorization: Bearer <token>
  - Request: { messageId: string, rating: 'positive' | 'negative', comment?: string }
  - Response: { success: boolean }
  - Auth: JWT required
  - Rate Limit: 100 requests/hour per user
```

### 6. WebSocket Connection Flow
```
Client Connect → Authenticate → Session Validation → Connection Established → Real-time Communication
       ↓             ↓              ↓                    ↓                      ↓
  Request WS    Send Token    Validate Session    Subscribe to Events    Bi-directional Messages
  Connection    & Session     & Permissions       Join User Channel      (Messages, Typing, etc.)
```

**WebSocket Events:**
- `connect`: Client connects to server
- `authenticate`: Client sends authentication token
- `session_ready`: Server confirms session validity
- `message_received`: New message received from other party
- `typing_start`: User started typing
- `typing_stop`: User stopped typing
- `message_delivered`: Message delivered to recipient
- `message_read`: Message read by recipient
- `context_updated`: Context information updated
- `error`: Error occurred in communication
- `disconnect`: Client disconnects

### 7. Data Flow Architecture

#### Message Processing Pipeline
```
Input Validation → Queue Processing → Context Enrichment → NLP Analysis → Knowledge Retrieval → Response Generation → Output Formatting
       ↓               ↓                    ↓                  ↓                ↓                   ↓                  ↓
  Sanitize &    Store in Message      Fetch User &      Extract Intent    Semantic Search    Combine Results    Format Response
  Validate      Queue for Async       Context Data      & Entities        in Vector DB       & Context          for Client
  Content       Processing            & History         & Sentiment       & RAG System       & Confidence       & Send
```

#### Context Processing Pipeline
```
Text Input → Content Validation → Metadata Extraction → NLP Processing → Entity Recognition → Vector Embedding → Storage & Indexing
      ↓             ↓                   ↓                  ↓                 ↓                   ↓                  ↓
  Receive      Validate Length    Extract Position    Analyze Text      Identify Entities   Generate Embedding  Store in Vector
  Text &       & Content Policy    & Source Info      Structure &      & Relationships     & Store in DB      DB with Metadata
  Metadata                       & Page Context      Sentiment
```

### 8. Error Handling & Retry Mechanisms

#### API Error Responses
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": "Additional error details",
    "timestamp": "ISO 8601 timestamp",
    "requestId": "Unique request identifier"
  }
}
```

#### Common Error Codes
- `AUTH_001`: Invalid authentication token
- `CHAT_001`: Session not found
- `CHAT_002`: Message too long
- `CONTEXT_001`: Context too large
- `CONTEXT_002`: Context not found
- `KB_001`: Knowledge base query failed
- `RATE_LIMIT`: Rate limit exceeded

#### Retry Strategies
- **Message Processing**: Exponential backoff (1s, 2s, 4s, 8s)
- **Context Processing**: Linear retry (3 attempts, 500ms intervals)
- **Database Operations**: 3 attempts with 100ms intervals
- **External API Calls**: 2 attempts with 1s intervals

### 9. Security Implementation

#### Authentication Flow
```
User Login → Generate JWT → Session Storage → Token Validation → Access Control → API Access
      ↓           ↓              ↓                ↓                ↓            ↓
  Validate    Sign Token    Store in Redis    Verify Signature   Check Scope  Allow/Deny
  Credentials  with Claims   with Expiry       & Expiry         & Permissions Request
```

#### Data Encryption
- API communication: HTTPS/TLS 1.3
- Database: Transparent Data Encryption (TDE)
- Message queue: Encrypted at rest
- Context data: AES-256 encryption for sensitive content

### 10. Monitoring & Observability

#### Key Metrics
- API response times (p50, p95, p99)
- Error rates by endpoint
- Active WebSocket connections
- Message processing throughput
- Context extraction success rate
- Knowledge base query performance

#### Logging Standards
- Request/response logs with correlation IDs
- Error logs with stack traces
- Performance metrics with timestamps
- Security events (authentication, authorization)
- Audit logs for data access and modifications

## Selected-Text Metadata Structure

### Core Metadata Object

```typescript
interface SelectedTextMetadata {
  // Identity and basic information
  id: string;                          // Unique identifier for this selection
  version: string;                     // Schema version for metadata
  text: string;                        // The selected text content
  length: number;                      // Character count
  wordCount: number;                   // Word count
  charCount: number;                   // Character count excluding spaces
  hash: string;                        // SHA-256 hash of the text content

  // Position and spatial information
  position: {
    x: number;                         // X coordinate of selection start
    y: number;                         // Y coordinate of selection start
    rect: DOMRect;                     // Full bounding rectangle
    relativePosition: {                // Position relative to viewport
      top: number;
      left: number;
      bottom: number;
      right: number;
    };
    viewportPercentage: {              // Position as percentage of viewport
      x: number;                       // Horizontal position (0-100)
      y: number;                       // Vertical position (0-100)
    };
  };

  // Source and document context
  source: {
    url: string;                       // Full URL where selection occurred
    origin: string;                    // Origin (protocol + domain)
    title: string;                     // Page title
    section: string;                   // Content section name
    chapter?: string;                  // Chapter if applicable
    subsection?: string;               // Subsection if applicable
    pageType: PageType;                // Type of content page
    documentId?: string;               // Unique document identifier
    documentTitle?: string;            // Document title if different
    documentVersion?: string;          // Document version
  };

  // Element and structural context
  element: {
    selector: string;                  // CSS selector path to element
    tagName: string;                   // HTML tag name
    elementType: ElementType;          // Categorized element type
    className: string;                 // CSS classes on the element
    id?: string;                       // Element ID if present
    attributes: Record<string, string>; // Other relevant attributes
    parentElements: string[];          // Ancestry of parent element selectors
    textBefore: string;                // Text before selection in element
    textAfter: string;                 // Text after selection in element
    fullElementText: string;           // Full text content of element
  };

  // Content analysis and processing
  analysis: {
    timestamp: Date;                   // When analysis was performed
    language: string;                  // Detected language (ISO 639-1)
    sentiment: Sentiment;              // Sentiment analysis result
    readability: ReadabilityScore;     // Readability metrics
    complexity: number;                // Complexity score (1-10)
    entities: Entity[];                // Named entities found
    keywords: Keyword[];               // Important keywords with relevance
    concepts: Concept[];               // Identified concepts and topics
    categories: string[];              // Content categories
    tags: string[];                    // Auto-generated tags
    summary: string;                   // Brief summary of selected text
  };

  // Context and relationship information
  context: {
    parentSection: string;             // Parent content section
    siblingElements: string[];         // Adjacent text elements
    relatedTopics: string[];           // Related topics identified
    difficultyLevel: DifficultyLevel;  // Educational difficulty level
    prerequisiteTopics?: string[];     // Prerequisite knowledge needed
    followupTopics?: string[];         // Topics that build on this
    topicHierarchy: string[];          // Full topic hierarchy path
    semanticNeighbors: string[];       // Semantically related content
  };

  // Processing and confidence metrics
  processing: {
    confidence: number;                // Overall confidence in analysis (0-1)
    processingTime: number;            // Time taken for analysis (ms)
    modelVersion: string;              // Version of NLP model used
    extractionMethod: ExtractionMethod; // How text was extracted
    cacheExpiry: Date;                 // When cached data expires
    validationStatus: ValidationStatus; // Validation result
  };

  // Usage and interaction tracking
  usage: {
    accessCount: number;               // Number of times accessed
    lastAccessed: Date;                // Last access timestamp
    firstAccessed: Date;               // First access timestamp
    associatedMessages: string[];      // Chat messages associated with this
    userFeedback: UserFeedback[];      // User feedback on this context
  };

  // Security and privacy
  security: {
    isSensitive: boolean;              // Contains sensitive information
    privacyLevel: PrivacyLevel;        // Privacy classification
    accessLevel: AccessLevel;          // Required access level
    piiDetected: boolean;              // Personal Identifiable Information
    piiEntities: PIIEntity[];          // Types of PII detected
  };
}

// Supporting interfaces for the metadata structure
interface Entity {
  type: EntityType;                    // Type of entity identified
  value: string;                       // The entity text
  confidence: number;                  // Confidence in the identification (0-1)
  start: number;                       // Start position in the text
  end: number;                         // End position in the text
  normalizedValue?: string;            // Normalized form of the entity
  uri?: string;                        // URI for linked data if applicable
}

interface Keyword {
  term: string;                        // The keyword term
  relevance: number;                   // Relevance score (0-1)
  frequency: number;                   // How many times it appears
  position: number[];                  // Positions where it appears
  weight: number;                      // Weighted importance
}

interface Concept {
  name: string;                        // Name of the concept
  uri: string;                         // URI identifier for the concept
  confidence: number;                  // Confidence in concept identification
  relatedConcepts: string[];           // Related concept URIs
  definition?: string;                 // Brief definition of the concept
  category: string;                    // Category this concept belongs to
}

interface UserFeedback {
  userId: string;                      // User who provided feedback
  rating: number;                      // Rating (1-5)
  comment?: string;                    // Optional comment
  timestamp: Date;                     // When feedback was provided
  type: 'helpful' | 'not-helpful' | 'accurate' | 'inaccurate' | 'other'; // Feedback type
}

interface PIIEntity {
  type: PIIType;                       // Type of PII detected
  value: string;                       // The PII value
  start: number;                       // Start position in text
  end: number;                         // End position in text
  confidence: number;                  // Confidence in PII detection
}

// Enumerated types
type EntityType = 'person' | 'place' | 'organization' | 'date' | 'concept' | 'term' | 'quantity' | 'event' | 'product' | 'other';
type PIIType = 'email' | 'phone' | 'address' | 'ssn' | 'credit-card' | 'name' | 'id-number' | 'other';

// Enumerated types for better type safety
type PageType = 'content' | 'summary' | 'exercise' | 'reference' | 'glossary' | 'bibliography' | 'appendix';
type ElementType = 'paragraph' | 'heading' | 'list-item' | 'code' | 'quote' | 'table' | 'figure' | 'caption';
type Sentiment = 'very-negative' | 'negative' | 'neutral' | 'positive' | 'very-positive';
type ReadabilityScore = 'elementary' | 'middle-school' | 'high-school' | 'college' | 'graduate';
type DifficultyLevel = 'beginner' | 'intermediate' | 'advanced' | 'expert';
type ExtractionMethod = 'user-selection' | 'auto-highlight' | 'api-call' | 'bookmark';
type ValidationStatus = 'pending' | 'valid' | 'invalid' | 'needs-review';
type PrivacyLevel = 'public' | 'internal' | 'confidential' | 'restricted';
type AccessLevel = 'public' | 'authenticated' | 'subscribed' | 'admin';

### Metadata Extraction Process

#### 1. Text Capture Phase
```
Selection Event → Text Extraction → Position Recording → Element Analysis → Context Gathering
       ↓              ↓                 ↓                ↓                   ↓
  Detect Selection  Extract Raw Text  Record Coordinates  Identify Element  Gather Page Context
  Range Object      with Formatting   & Bounding Box      Type & Attributes  URL, Title, Section
```

**Detailed Steps:**
1. **Selection Detection**: Monitor for user text selection events
2. **Text Extraction**: Extract selected text while preserving formatting
3. **Position Recording**: Capture exact coordinates and dimensions
4. **Element Analysis**: Identify the containing HTML element and its properties
5. **Context Gathering**: Collect page-level context information

#### 2. Content Analysis Phase
```
Text Input → Language Detection → Sentiment Analysis → Entity Recognition → Keyword Extraction
     ↓            ↓                   ↓                    ↓                   ↓
  Process    Detect Language      Analyze Sentiment    Identify Entities    Extract Keywords
  Text       and Encoding         and Tone           and Relationships      and Concepts
```

**Detailed Steps:**
1. **Language Detection**: Identify the language of the selected text
2. **Sentiment Analysis**: Determine the emotional tone of the content
3. **Entity Recognition**: Identify named entities (people, places, organizations)
4. **Keyword Extraction**: Extract important terms and concepts
5. **Readability Assessment**: Analyze text complexity and reading level

#### 3. Context Enrichment Phase
```
Basic Data → Relationship Mapping → Difficulty Assessment → Topic Classification → Metadata Assembly
     ↓             ↓                    ↓                     ↓                   ↓
  Add Context  Identify Related      Determine Level      Categorize Content   Create Metadata
  Information  Elements & Topics     of Complexity        by Subject Area      Object
```

**Detailed Steps:**
1. **Relationship Mapping**: Identify related content and semantic neighbors
2. **Difficulty Assessment**: Evaluate educational difficulty level
3. **Topic Classification**: Categorize content by subject area
4. **Metadata Assembly**: Combine all information into metadata object
5. **Validation**: Validate metadata completeness and accuracy

#### 4. Security & Privacy Phase
```
Content → PII Detection → Sensitive Data Scan → Privacy Classification → Security Validation
   ↓          ↓                ↓                    ↓                      ↓
Analyze    Detect PII      Identify Sensitive    Assign Privacy Level   Validate Security
Text       Elements        Information           and Access Controls    Compliance
```

**Detailed Steps:**
1. **PII Detection**: Scan for personal identifiable information
2. **Sensitive Data Scan**: Identify sensitive content types
3. **Privacy Classification**: Assign appropriate privacy level
4. **Access Control**: Determine required access permissions
5. **Security Validation**: Ensure compliance with security policies

### Storage and Retrieval Architecture

#### Database Schema
```sql
-- Metadata storage table
CREATE TABLE selected_text_metadata (
  id UUID PRIMARY KEY,
  version VARCHAR(10) NOT NULL,
  text_content TEXT NOT NULL,
  text_hash VARCHAR(64) UNIQUE NOT NULL, -- SHA-256 hash
  word_count INTEGER NOT NULL,
  char_count INTEGER NOT NULL,

  -- Position data (stored as JSONB for flexibility)
  position_data JSONB NOT NULL,

  -- Source context
  source_url TEXT NOT NULL,
  source_title TEXT NOT NULL,
  source_section TEXT,
  page_type VARCHAR(20) NOT NULL,

  -- Element context
  element_selector TEXT NOT NULL,
  element_type VARCHAR(20) NOT NULL,
  element_attributes JSONB,

  -- Analysis results
  analysis_data JSONB NOT NULL,
  entities JSONB,
  keywords JSONB,
  concepts JSONB,

  -- Context relationships
  context_data JSONB NOT NULL,

  -- Processing metrics
  confidence_score DECIMAL(3,2) NOT NULL,
  processing_time_ms INTEGER NOT NULL,
  model_version VARCHAR(20) NOT NULL,

  -- Security and privacy
  is_sensitive BOOLEAN DEFAULT FALSE,
  privacy_level VARCHAR(20) DEFAULT 'public',
  access_level VARCHAR(20) DEFAULT 'public',
  pii_detected BOOLEAN DEFAULT FALSE,

  -- Timestamps
  created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
  expiry_at TIMESTAMP WITH TIME ZONE,

  -- Indexes for performance
  INDEX idx_text_hash (text_hash),
  INDEX idx_source_url (source_url),
  INDEX idx_created_at (created_at),
  INDEX idx_expiry_at (expiry_at),
  GIN idx_entities (entities), -- For full-text search on entities
  GIN idx_keywords (keywords), -- For keyword-based queries
  GIN idx_concepts (concepts)  -- For concept-based queries
);
```

#### Caching Strategy
- **Redis Cache**: Store frequently accessed metadata with 24-hour TTL
- **Memory Cache**: In-memory cache for active session metadata
- **CDN Integration**: Cache public metadata at edge locations
- **Cache Invalidation**: Automatic invalidation when source content changes

#### Retrieval Process
```
Request → Cache Check → Database Query → Metadata Assembly → Response Format
    ↓         ↓            ↓                ↓               ↓
Receive    Check Cache   Query Database   Build Object    Format Response
Request    for Hit       if Cache Miss    with Relations  for Client
```

### Performance Considerations

#### Processing Limits
- **Text Length**: Maximum 5000 characters per selection
- **Processing Time**: Maximum 5 seconds per extraction
- **Concurrent Operations**: Maximum 100 concurrent extractions per instance
- **Memory Usage**: Maximum 100MB per extraction process

#### Optimization Strategies
- **Batch Processing**: Process multiple selections together when possible
- **Caching**: Cache results of expensive NLP operations
- **Asynchronous Processing**: Use message queues for non-critical operations
- **Incremental Updates**: Update only changed metadata fields

## Responsive Design Rules

### Desktop Layout (≥1024px)

#### Widget Specifications
- **Position**: Fixed to bottom-right corner with 24px margin from viewport edges
- **Dimensions**: 380px width × 520px height (default), expandable to 450px × 650px
- **Trigger Button**: 60px diameter circular button with 12px margin from viewport edge
- **Z-index**: 9999 to ensure visibility above all content
- **Shadow**: 0 10px 25px rgba(0,0,0,0.15) for depth perception
- **Border Radius**: 16px for modern appearance
- **Animation**: 0.3s ease-in-out slide-in from bottom-right

#### Layout Behavior
- **Scroll Behavior**: Fixed position during page scroll
- **Collision Handling**: Reposition if conflicts with other UI elements
- **Screen Edge Detection**: Maintain minimum 16px padding from all edges
- **Overlap Prevention**: Adjust position if overlapping with other floating elements
- **Focus Management**: Accessible via keyboard navigation (Tab order)

#### Content Adaptation
- **Message Display**: Show full message content with timestamps
- **Input Area**: Full-width with attachment and voice input options
- **Quick Actions**: Show 4-6 quick reply buttons when available
- **Avatars**: Display user and bot avatars in conversation
- **Message Bubbles**: Full styling with context indicators

### Tablet Layout (768px - 1023px)

#### Widget Specifications
- **Position**: Bottom-right fixed position with 20px margin
- **Dimensions**: 340px width × 480px height (default), expandable to 400px × 600px
- **Trigger Button**: 55px diameter with 16px margin from viewport edge
- **Adaptations**: Reduced padding and font sizes to optimize space
- **Touch Optimization**: Larger touch targets (minimum 44px) for easier interaction

#### Layout Behavior
- **Screen Edge Detection**: Maintain 20px padding from all edges
- **Keyboard Handling**: Auto-expand when input is focused to avoid obstruction
- **Orientation Support**: Adapt to both portrait and landscape orientations
- **Split View**: Handle split-screen mode by reducing size appropriately

#### Content Adaptation
- **Message Display**: Compact view with optional timestamp toggle
- **Input Area**: Simplified with essential actions only
- **Quick Actions**: Show 3-4 most relevant quick replies
- **Avatars**: Optional display (can be toggled off to save space)
- **Message Bubbles**: Reduced padding for better space utilization

#### Responsive Breakpoints
```css
/* Large Tablet */
@media (min-width: 992px) and (max-width: 1023px) {
  .chat-widget {
    width: 360px;
    height: 500px;
  }
}

/* Small Tablet */
@media (min-width: 768px) and (max-width: 991px) {
  .chat-widget {
    width: 320px;
    height: 460px;
  }
}
```

### Mobile Layout (<768px)

#### Widget Specifications
- **Position**: Bottom sheet style covering full viewport width
- **Height**: 70% of viewport height (maximum 600px, minimum 400px)
- **Trigger Button**: 50px diameter with 16px margin from viewport edge
- **Animation**: Slide-up from bottom with backdrop overlay
- **Gesture Support**: Swipe-to-dismiss and drag-to-resize capabilities

#### Layout Behavior
- **Modal Presentation**: Overlay style with semi-transparent backdrop
- **Gesture Handling**:
  - Swipe down to minimize
  - Swipe up to expand to full screen
  - Drag edges to resize (if enabled)
- **Keyboard Awareness**: Adjust height when virtual keyboard appears
- **Safe Areas**: Respect device-specific safe areas (iPhone X+ notches, etc.)

#### Content Adaptation
- **Header**: Collapsible with minimize/close options
- **Message Display**: Full-width bubbles with reduced padding
- **Input Area**: Optimized for thumb-friendly interaction
- **Quick Actions**: Vertical list instead of horizontal row
- **Attachments**: Simplified picker with mobile-optimized options

#### Mobile-First Adaptations
```css
/* Large Mobile */
@media (min-width: 576px) and (max-width: 767px) {
  .chat-widget {
    width: 320px;
    margin: 0 auto;
    border-radius: 16px 16px 0 0;
  }
}

/* Small Mobile */
@media (max-width: 575px) {
  .chat-widget {
    width: 100%;
    height: 65vh;
    border-radius: 16px 16px 0 0;
  }
}
```

### Responsive Utility Classes

#### CSS Utility Classes
```css
/* Position utilities */
.chat-position-bottom-right { position: fixed; bottom: 1.5rem; right: 1.5rem; }
.chat-position-bottom-center { position: fixed; bottom: 1.5rem; left: 50%; transform: translateX(-50%); }
.chat-position-sidebar { position: fixed; top: 0; right: 0; height: 100vh; }

/* Size utilities */
.chat-size-compact { width: 300px; height: 400px; }
.chat-size-default { width: 380px; height: 520px; }
.chat-size-expanded { width: 450px; height: 650px; }

/* Mobile utilities */
.chat-mobile-fullscreen { width: 100vw; height: 100vh; border-radius: 0; }
.chat-mobile-bottom-sheet { width: 100%; height: 70vh; border-radius: 16px 16px 0 0; }
```

#### JavaScript Responsive Utilities
```typescript
interface ResponsiveConfig {
  breakpoints: {
    mobile: number;      // <768px
    tablet: number;      // 768px-1023px
    desktop: number;     // ≥1024px
  };
  mobileConfig: MobileConfig;
  tabletConfig: TabletConfig;
  desktopConfig: DesktopConfig;
}

interface MobileConfig {
  widgetHeight: string;  // '70vh', '80vh', etc.
  triggerSize: number;   // Button diameter in pixels
  showAvatars: boolean;  // Whether to show avatars
  maxInputLength: number; // Max characters in input field
}

interface TabletConfig {
  widgetWidth: string;   // '320px', '360px', etc.
  triggerSize: number;   // Button diameter in pixels
  compactMode: boolean;  // Whether to use compact layout
}

interface DesktopConfig {
  widgetSize: { width: string; height: string };
  triggerSize: number;   // Button diameter in pixels
  persistent: boolean;   // Whether widget stays open
  position: 'fixed' | 'sidebar';
}
```

### Orientation Handling

#### Portrait Mode (Mobile)
- **Widget Height**: 70% of viewport height
- **Input Focus**: Adjust height to accommodate virtual keyboard
- **Message Layout**: Vertical stack with full-width bubbles
- **Navigation**: Swipe gestures prioritized over button clicks

#### Landscape Mode (Mobile/Tablet)
- **Widget Dimensions**: Adapt to wider, shorter layout
- **Input Area**: Optimize for thumb access in landscape
- **Message Display**: Consider horizontal scrolling for long messages
- **Trigger Position**: May move to accommodate landscape layout

### Accessibility Considerations

#### Screen Reader Support
- **ARIA Labels**: Proper labeling for all interactive elements
- **Focus Management**: Logical tab order and focus indicators
- **Announcements**: Notify screen readers of new messages and state changes
- **Landmarks**: Use proper ARIA landmarks for widget structure

#### Keyboard Navigation
- **Tab Order**: Logical progression through widget elements
- **Shortcuts**: Keyboard shortcuts for common actions (ESC to close)
- **Focus Indicators**: Visible focus states for all interactive elements
- **Skip Links**: Option to skip to main content if widget is present

#### Reduced Motion
- **Animations**: Respect user's reduced motion preferences
- **Transitions**: Minimal or disabled animations when requested
- **Auto-play**: Disable auto-playing content for motion-sensitive users

### Performance Optimization

#### Resource Management
- **Bundle Size**: Optimize CSS and JavaScript for mobile networks
- **Image Optimization**: Responsive images with appropriate sizes
- **Lazy Loading**: Load non-critical assets after initial render
- **Caching**: Aggressive caching for repeated interactions

#### Rendering Performance
- **Virtual Scrolling**: For long message histories
- **Intersection Observer**: For efficient visibility detection
- **Debounced Events**: For resize and scroll event handling
- **CSS Containment**: For isolated rendering performance

### Testing Requirements

#### Device Testing
- **Desktop**: Multiple screen sizes and resolutions
- **Tablet**: Both portrait and landscape orientations
- **Mobile**: Various device sizes and OS versions
- **Cross-browser**: Chrome, Safari, Firefox, Edge compatibility

#### Responsive Testing
- **Breakpoint Testing**: Verify behavior at each breakpoint
- **Orientation Changes**: Test dynamic orientation switching
- **Zoom Levels**: Test at 200% zoom for accessibility
- **Network Conditions**: Test under various network speeds

#### Accessibility Testing
- **Screen Readers**: Test with NVDA, JAWS, VoiceOver
- **Keyboard Navigation**: Full functionality without mouse
- **Color Contrast**: WCAG AA compliance verification
- **Focus Management**: Proper focus handling in all states

### Acceptance Criteria
- [ ] Chat widget renders correctly across all device sizes
- [ ] Text selection captures and processes metadata properly
- [ ] Backend services handle conversation flow as specified
- [ ] Responsive design follows defined breakpoints and layouts
- [ ] Performance requirements are met