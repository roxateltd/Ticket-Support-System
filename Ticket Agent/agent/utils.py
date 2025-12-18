"""
Utility functions and error classes for the ticket agent.
"""

import logging
import sys
from typing import Optional
from datetime import datetime


# ============================================================================
# Logging Setup
# ============================================================================

def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """
    Set up a logger with the specified name and level.
    
    Args:
        name: Logger name (typically __name__)
        level: Logging level (default: INFO)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(level)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(formatter)
        
        logger.addHandler(console_handler)
    
    return logger


# Default logger
logger = setup_logger(__name__)


# ============================================================================
# Custom Exceptions
# ============================================================================

class TicketAgentError(Exception):
    """Base exception for ticket agent errors."""
    pass


class ValidationError(TicketAgentError):
    """Raised when validation fails."""
    pass


class APIError(TicketAgentError):
    """Raised when API call fails."""
    pass


class SpeechError(TicketAgentError):
    """Raised when speech processing fails."""
    pass


class ConfigError(TicketAgentError):
    """Raised when configuration is invalid."""
    pass


# API-specific exceptions
class APIConnectionError(APIError):
    """Raised when API connection fails."""
    pass


class APIAuthenticationError(APIError):
    """Raised when API authentication fails."""
    pass


class APIRequestError(APIError):
    """Raised when API request is invalid."""
    pass


class APIResponseError(APIError):
    """Raised when API response is invalid."""
    pass


class APIRateLimitError(APIError):
    """Raised when API rate limit is exceeded."""
    pass


# ============================================================================
# Error Handlers
# ============================================================================

def handle_error(error: Exception, context: str = "") -> str:
    """
    Handle an error and return a user-friendly message.
    
    Args:
        error: The exception that occurred
        context: Additional context about where the error occurred
    
    Returns:
        User-friendly error message
    """
    error_msg = str(error)
    if context:
        logger.error(f"{context}: {error_msg}", exc_info=True)
    else:
        logger.error(error_msg, exc_info=True)
    
    if isinstance(error, ValidationError):
        return f"Validation error: {error_msg}"
    elif isinstance(error, APIError):
        return "An error occurred while contacting the system. Please try again later."
    elif isinstance(error, SpeechError):
        return "There was an issue with voice processing. Please try again."
    else:
        return "An unexpected error occurred. Please contact support."


__all__ = [
    'setup_logger',
    'logger',
    'TicketAgentError',
    'ValidationError',
    'APIError',
    'SpeechError',
    'ConfigError',
    'APIConnectionError',
    'APIAuthenticationError',
    'APIRequestError',
    'APIResponseError',
    'APIRateLimitError',
    'handle_error',
]
