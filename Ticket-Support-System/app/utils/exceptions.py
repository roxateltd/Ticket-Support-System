from fastapi import HTTPException
from starlette import status


class TicketNotFoundError(HTTPException):
    """Raised when a ticket is not found"""
    def __init__(self, ticket_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Ticket with ID {ticket_id} not found"
        )


class InvalidStatusTransitionError(HTTPException):
    """Raised when an invalid status transition is attempted"""
    def __init__(self, current_status: str, new_status: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot transition from '{current_status}' to '{new_status}'"
        )


class InvalidInputError(HTTPException):
    """Raised when input validation fails"""
    def __init__(self, message: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=message
        )


class UnauthorizedError(HTTPException):
    """Raised when authentication fails"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )


class ForbiddenError(HTTPException):
    """Raised when user doesn't have permission"""
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions"
        )
