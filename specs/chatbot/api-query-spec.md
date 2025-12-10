# Chatbot API Specification

## Overview
This document specifies the backend API for the Chatbot service, focusing on the `/query` endpoint that allows clients to send user queries and receive AI-generated responses.

## 1. API Endpoint

### 1.1 `/query` Endpoint
The primary endpoint for sending user queries to the chatbot and receiving responses.

#### HTTP Method
- `POST`

#### Endpoint URL
- Production: `https://api.yourdomain.com/v1/query`
- Development: `http://localhost:8000/v1/query`

#### Authentication
- Bearer token authentication required in header
- Header: `Authorization: Bearer {token}`

## 2. Request Schema

### 2.1 Headers
```
Content-Type: application/json
Authorization: Bearer {token}
X-Request-ID: {optional request identifier}
```

### 2.2 Request Body Schema
```json
{
  "type": "object",
  "properties": {
    "message": {
      "type": "string",
      "description": "The user's message/query to the chatbot",
      "minLength": 1,
      "maxLength": 2000
    },
    "sessionId": {
      "type": "string",
      "description": "Unique identifier for the conversation session",
      "pattern": "^[a-zA-Z0-9-_]+$",
      "maxLength": 128
    },
    "userId": {
      "type": "string",
      "description": "Unique identifier for the user (optional)",
      "pattern": "^[a-zA-Z0-9-_]+$",
      "maxLength": 128
    },
    "context": {
      "type": "object",
      "description": "Additional context for the conversation",
      "properties": {
        "previousMessages": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "role": {
                "type": "string",
                "enum": ["user", "assistant"]
              },
              "content": {
                "type": "string"
              },
              "timestamp": {
                "type": "string",
                "format": "date-time"
              }
            },
            "required": ["role", "content"]
          },
          "maxItems": 20
        },
        "metadata": {
          "type": "object",
          "description": "Additional metadata about the request"
        }
      }
    },
    "stream": {
      "type": "boolean",
      "description": "Whether to stream the response or return complete response",
      "default": false
    },
    "model": {
      "type": "string",
      "description": "The model to use for generating the response (optional)",
      "enum": ["gpt-4", "gpt-3.5-turbo", "claude-3", "custom-model"],
      "default": "gpt-4"
    }
  },
  "required": ["message", "sessionId"],
  "additionalProperties": false
}
```

### 2.3 Example Request
```json
{
  "message": "What is the capital of France?",
  "sessionId": "session_12345",
  "userId": "user_67890",
  "context": {
    "previousMessages": [
      {
        "role": "user",
        "content": "Hello, can you help me?",
        "timestamp": "2023-10-01T10:00:00Z"
      },
      {
        "role": "assistant",
        "content": "Of course! How can I help you today?",
        "timestamp": "2023-10-01T10:00:05Z"
      }
    ],
    "metadata": {
      "source": "web",
      "device": "desktop"
    }
  },
  "stream": false,
  "model": "gpt-4"
}
```

## 3. Response Schema

### 3.1 Success Response (200 OK)
```json
{
  "type": "object",
  "properties": {
    "id": {
      "type": "string",
      "description": "Unique identifier for the response"
    },
    "object": {
      "type": "string",
      "enum": ["chat.completion"],
      "description": "Object type"
    },
    "created": {
      "type": "integer",
      "description": "Unix timestamp of when the response was created"
    },
    "model": {
      "type": "string",
      "description": "The model used to generate the response"
    },
    "choices": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "index": {
            "type": "integer",
            "description": "Index of the choice"
          },
          "message": {
            "type": "object",
            "properties": {
              "role": {
                "type": "string",
                "enum": ["assistant"]
              },
              "content": {
                "type": "string",
                "description": "The chatbot's response to the user's query"
              }
            },
            "required": ["role", "content"]
          },
          "finish_reason": {
            "type": "string",
            "enum": ["stop", "length", "content_filter", "function_call", "tool_calls"]
          }
        },
        "required": ["index", "message", "finish_reason"]
      }
    },
    "usage": {
      "type": "object",
      "properties": {
        "prompt_tokens": {
          "type": "integer",
          "description": "Number of tokens in the prompt"
        },
        "completion_tokens": {
          "type": "integer",
          "description": "Number of tokens in the completion"
        },
        "total_tokens": {
          "type": "integer",
          "description": "Total number of tokens used"
        }
      },
      "required": ["prompt_tokens", "completion_tokens", "total_tokens"]
    },
    "sessionId": {
      "type": "string",
      "description": "The session ID associated with this conversation"
    }
  },
  "required": ["id", "object", "created", "model", "choices", "usage", "sessionId"]
}
```

### 3.2 Example Success Response
```json
{
  "id": "chatcmpl-123456789",
  "object": "chat.completion",
  "created": 1677610602,
  "model": "gpt-4",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "The capital of France is Paris."
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 15,
    "completion_tokens": 8,
    "total_tokens": 23
  },
  "sessionId": "session_12345"
}
```

### 3.3 Streaming Response (if stream=true)
If the `stream` parameter is set to `true`, the API will return a Server-Sent Events (SSE) stream with JSON payloads:
```
data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"role":"assistant"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":"The"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":" capital"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":" of"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":" France"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":" is"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":" Paris"},"finish_reason":null}]}

data: {"id":"chatcmpl-12345","object":"chat.completion.chunk","created":1677610602,"model":"gpt-4","choices":[{"index":0,"delta":{"content":"."},"finish_reason":"stop"}]}

data: [DONE]
```

## 4. Error Handling Specification

### 4.1 HTTP Status Codes
- `200 OK`: Request processed successfully
- `400 Bad Request`: Invalid request parameters or body
- `401 Unauthorized`: Missing or invalid authentication token
- `403 Forbidden`: Insufficient permissions
- `422 Unprocessable Entity`: Request body validation failed
- `429 Too Many Requests`: Rate limit exceeded
- `500 Internal Server Error`: Unexpected server error
- `502 Bad Gateway`: Upstream service error
- `503 Service Unavailable`: Service temporarily unavailable

### 4.2 Error Response Schema
```json
{
  "type": "object",
  "properties": {
    "error": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "description": "Application-specific error code"
        },
        "message": {
          "type": "string",
          "description": "Human-readable error message"
        },
        "type": {
          "type": "string",
          "description": "Error category/type"
        },
        "param": {
          "type": "string",
          "description": "Parameter that caused the error (if applicable)"
        },
        "details": {
          "type": "object",
          "description": "Additional error details (optional)"
        }
      },
      "required": ["code", "message", "type"]
    }
  },
  "required": ["error"]
}
```

### 4.3 Example Error Responses

#### 400 Bad Request
```json
{
  "error": {
    "code": "invalid_request_error",
    "message": "Message field is required and cannot be empty",
    "type": "invalid_request_error",
    "param": "message"
  }
}
```

#### 401 Unauthorized
```json
{
  "error": {
    "code": "authentication_error",
    "message": "Invalid or missing API key",
    "type": "authentication_error"
  }
}
```

#### 429 Rate Limit Exceeded
```json
{
  "error": {
    "code": "rate_limit_error",
    "message": "You exceeded your request rate limit",
    "type": "rate_limit_error"
  }
}
```

### 4.4 Error Handling Behavior
- All error responses will include appropriate HTTP status codes
- Error messages should be informative but not expose internal system details
- Rate limiting should implement exponential backoff
- Authentication failures should not reveal whether a user exists

## 5. API Flow

### 5.1 Complete Flow
1. Client prepares request with message and session information
2. Client sends POST request to `/v1/query` with proper headers
3. Server validates request parameters and authentication
4. Server processes the query using the selected model
5. Server returns response with appropriate status code
6. Client handles response or error appropriately
7. If streaming, client handles SSE events and reconstructs the full response

### 5.2 Retry Logic
- Client should implement exponential backoff for failed requests
- Retry on 5xx errors, not on 4xx errors (except 429)
- Maximum of 3 retries with 1s, 2s, 4s delays

## 6. Performance Requirements
- Response time: 95% of requests should respond within 3 seconds
- Availability: 99.9% uptime
- Rate limiting: 100 requests per minute per user
- Concurrency: Support up to 1000 concurrent connections

## 7. Security Considerations
- All requests must use HTTPS
- API keys should be rotated regularly
- Input validation to prevent injection attacks
- Rate limiting to prevent abuse
- Content filtering for inappropriate content
- Session management with proper expiration

## 8. Acceptance Criteria
- [ ] `/query` endpoint accepts valid requests and returns appropriate responses
- [ ] Request validation works correctly for all required fields
- [ ] Error handling returns proper status codes and messages
- [ ] Streaming responses work when requested
- [ ] Authentication and rate limiting function properly
- [ ] All API specifications match the documented schemas