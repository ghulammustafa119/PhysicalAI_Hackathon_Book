"""
Logging middleware for tracking requests and responses
"""

import time
import uuid
import logging
from typing import Callable, Any
from fastapi import Request, Response
from fastapi.responses import StreamingResponse
import json


class LoggingMiddleware:
    """
    Middleware for logging HTTP requests and responses
    """

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    async def __call__(self, request: Request, call_next: Callable) -> Response:
        # Generate request ID for tracking
        request_id = str(uuid.uuid4())
        start_time = time.time()

        # Log request
        self.logger.info(
            "Request started",
            extra={
                "request_id": request_id,
                "method": request.method,
                "url": str(request.url),
                "headers": dict(request.headers),
                "client": request.client.host if request.client else None,
            }
        )

        try:
            # Process request
            response: Response = await call_next(request)

            # Calculate response time
            response_time = time.time() - start_time

            # Log response
            self.logger.info(
                "Request completed",
                extra={
                    "request_id": request_id,
                    "status_code": response.status_code,
                    "response_time": response_time,
                    "content_length": response.headers.get("content-length", 0),
                }
            )

            # Add request ID to response headers
            response.headers["X-Request-ID"] = request_id

            return response

        except Exception as e:
            # Calculate response time even for errors
            response_time = time.time() - start_time

            # Log error
            self.logger.error(
                "Request failed",
                extra={
                    "request_id": request_id,
                    "error": str(e),
                    "response_time": response_time,
                }
            )

            # Re-raise the exception
            raise


def setup_logging_middleware(app):
    """
    Setup logging middleware for the FastAPI application
    """
    from starlette.middleware import Middleware
    from starlette.middleware.base import BaseHTTPMiddleware

    class FastAPILoggingMiddleware(BaseHTTPMiddleware):
        async def dispatch(self, request, call_next):
            middleware = LoggingMiddleware()
            return await middleware(request, call_next)

    app.add_middleware(FastAPILoggingMiddleware)