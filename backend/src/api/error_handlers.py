from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from typing import Union
import logging
import traceback
from pydantic import BaseModel


# Custom error response model
class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    message: str
    details: dict = None
    timestamp: str = None
    request_id: str = None


# Custom exceptions
class PersonalizationException(Exception):
    """Base exception for personalization-related errors"""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class TranslationException(Exception):
    """Base exception for translation-related errors"""
    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class UserProfileNotFoundException(PersonalizationException):
    """Raised when a user profile is not found"""
    pass


class UserPreferencesNotFoundException(PersonalizationException):
    """Raised when user preferences are not found"""
    pass


class UserProgressNotFoundException(PersonalizationException):
    """Raised when user progress is not found"""
    pass


class ContentMetadataNotFoundException(PersonalizationException):
    """Raised when content metadata is not found"""
    pass


class TranslationNotFoundException(TranslationException):
    """Raised when a translation is not found"""
    pass


class GlossaryTermNotFoundException(TranslationException):
    """Raised when a glossary term is not found"""
    pass


class DatabaseConnectionException(Exception):
    """Raised when there's a database connection issue"""
    def __init__(self, message: str = "Database connection failed"):
        self.message = message
        super().__init__(self.message)


class RedisConnectionException(Exception):
    """Raised when there's a Redis connection issue"""
    def __init__(self, message: str = "Redis connection failed"):
        self.message = message
        super().__init__(self.message)


# Exception handlers
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    logging.error(f"HTTP Exception: {exc.status_code} - {exc.detail}")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": "HTTP_Exception",
            "message": str(exc.detail),
            "details": {"status_code": exc.status_code},
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


async def personalization_exception_handler(request: Request, exc: PersonalizationException):
    """Handle personalization exceptions"""
    logging.error(f"Personalization Exception: {exc.message}")

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "success": False,
            "error": "Personalization_Exception",
            "message": exc.message,
            "details": exc.details,
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


async def translation_exception_handler(request: Request, exc: TranslationException):
    """Handle translation exceptions"""
    logging.error(f"Translation Exception: {exc.message}")

    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "success": False,
            "error": "Translation_Exception",
            "message": exc.message,
            "details": exc.details,
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


async def database_exception_handler(request: Request, exc: DatabaseConnectionException):
    """Handle database exceptions"""
    logging.error(f"Database Exception: {exc.message}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Database_Exception",
            "message": "A database error occurred",
            "details": {"error_detail": exc.message},
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


async def redis_exception_handler(request: Request, exc: RedisConnectionException):
    """Handle Redis exceptions"""
    logging.error(f"Redis Exception: {exc.message}")

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "Redis_Exception",
            "message": "A cache error occurred",
            "details": {"error_detail": exc.message},
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logging.error(f"General Exception: {str(exc)}")
    logging.error(f"Traceback: {traceback.format_exc()}")

    # In production, you might want to return a generic message instead of the actual error
    error_message = str(exc) if __debug__ else "An internal server error occurred"

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": "General_Exception",
            "message": error_message,
            "details": {
                "error_type": type(exc).__name__,
                "traceback": traceback.format_exc() if __debug__ else None
            },
            "request_id": getattr(request.state, 'request_id', None) if hasattr(request.state, 'request_id') else None
        }
    )


# Add middleware to set request ID
async def add_request_id_middleware(request: Request, call_next):
    """Add request ID to request state for tracking"""
    import uuid
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.state.request_id
    return response


# Setup error handlers for FastAPI app
def setup_error_handlers(app):
    """Setup error handlers for the FastAPI application"""
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(PersonalizationException, personalization_exception_handler)
    app.add_exception_handler(TranslationException, translation_exception_handler)
    app.add_exception_handler(DatabaseConnectionException, database_exception_handler)
    app.add_exception_handler(RedisConnectionException, redis_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)

    # Add middleware
    app.middleware("http")(add_request_id_middleware)

    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )