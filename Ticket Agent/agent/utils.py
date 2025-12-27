"""
Utility classes and functions for the Ticket Agent

Defines custom exceptions and helper utilities
"""


class APIError(Exception):
    """Base exception for API-related errors"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class APIConnectionError(APIError):
    """Error connecting to the API"""
    pass


class APIAuthenticationError(APIError):
    """Error authenticating with the API"""
    pass


class APIRequestError(APIError):
    """Error in the API request"""
    pass


class APIResponseError(APIError):
    """Error in the API response"""
    pass


class APIRateLimitError(APIError):
    """API rate limit exceeded"""
    def __init__(self, message: str, retry_after: int = None, details: dict = None):
        super().__init__(message, details)
        self.retry_after = retry_after
