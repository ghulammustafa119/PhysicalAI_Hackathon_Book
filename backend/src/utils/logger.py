"""
Structured logging configuration for production
"""

import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any
from pythonjsonlogger import jsonlogger
import os


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """
    Custom JSON formatter for structured logging
    """

    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        log_record['timestamp'] = datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%S.%fZ')
        log_record['level'] = record.levelname
        log_record['logger'] = record.name
        if hasattr(record, 'module'):
            log_record['module'] = record.module
        if hasattr(record, 'funcName'):
            log_record['function'] = record.funcName
        if hasattr(record, 'lineno'):
            log_record['line'] = record.lineno


def setup_logging():
    """
    Set up structured logging for the application
    """
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()

    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level))

    # Remove default handlers to avoid duplicate logs
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)

    # Create console handler with custom formatter
    console_handler = logging.StreamHandler(sys.stdout)

    # Use JSON formatter for production, regular formatter for development
    if os.getenv('DEBUG', 'False').lower() == 'true':
        # Use regular formatter for development
        console_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
        )
    else:
        # Use JSON formatter for production
        console_handler.setFormatter(
            CustomJsonFormatter(
                '%(timestamp)s %(level)s %(logger)s %(message)s %(module)s %(function)s %(line)s'
            )
        )

    logger.addHandler(console_handler)

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Get a named logger instance
    """
    return logging.getLogger(name)


def log_exception(exc: Exception, context: str = ""):
    """
    Log exception with context
    """
    logger = get_logger(__name__)
    logger.error(
        "Exception occurred",
        extra={
            "context": context,
            "exception_type": type(exc).__name__,
            "exception_message": str(exc),
            "exception_args": exc.args
        }
    )


# Initialize logging when module is imported
setup_logging()