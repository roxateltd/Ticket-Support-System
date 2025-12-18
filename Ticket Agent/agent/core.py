"""Core utilities for Ticket Agent System.

This module provides foundational utilities used across all phases:
- Logging setup and configuration
- Error handling and custom exceptions
- Utility functions
"""

import logging
from typing import Any, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


class TicketAgentError(Exception):
    """Base exception for Ticket Agent system."""
    
    def __init__(self, message: str, error_code: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        """Initialize TicketAgentError.
        
        Args:
            message: Error message
            error_code: Error code for classification
            details: Additional error details
        """
        self.message = message
        self.error_code = error_code or "UNKNOWN"
        self.details = details or {}
        self.timestamp = datetime.now()
        super().__init__(self.message)
    
    def __str__(self) -> str:
        """Return formatted error message."""
        return f"[{self.error_code}] {self.message}"


@dataclass
class LogConfig:
    """Logging configuration."""
    
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    file_path: Optional[str] = None


def setup_logger(
    name: str,
    level: str = "INFO",
    log_file: Optional[str] = None
) -> logging.Logger:
    """Setup and configure logger for a module.
    
    Args:
        name: Logger name (usually __name__)
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional file path for file handler
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Prevent duplicate handlers
    if logger.handlers:
        return logger
    
    # Set level
    log_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    
    # Add console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # Add file handler if specified
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (IOError, OSError) as e:
            logger.warning(f"Could not create log file {log_file}: {e}")
    
    return logger


def reset_logger(name: str) -> None:
    """Reset logger (remove all handlers).
    
    Useful for testing.
    
    Args:
        name: Logger name
    """
    logger = logging.getLogger(name)
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)


# Module logger
logger = setup_logger(__name__)
