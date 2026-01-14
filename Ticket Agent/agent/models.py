"""
Data Models for API Requests and Responses

This module defines Pydantic models for all data structures used in API
communication with the Ticket Support System, ensuring type safety and
validation throughout the application.
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict
from enum import Enum


# ============================================================================
# Enums
# ============================================================================

class PriorityLevel(str, Enum):
    """Ticket priority levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TicketStatus(str, Enum):
    """Ticket status values"""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    ON_HOLD = "on_hold"
    RESOLVED = "resolved"
    CLOSED = "closed"


# ============================================================================
# Company & Department Models
# ============================================================================

class Department(BaseModel):
    """
    Department model representing a support department.
    
    Attributes:
        id: Unique department identifier
        name: Department name
        description: Optional department description
        email: Optional contact email
        phone: Optional contact phone
    """
    id: str = Field(..., description="Unique department ID")
    name: str = Field(..., description="Department name")
    description: Optional[str] = Field(None, description="Department description")
    email: Optional[str] = Field(None, description="Department email")
    phone: Optional[str] = Field(None, description="Department phone")
    
    model_config = ConfigDict(use_enum_values=True)


class Company(BaseModel):
    """
    Company model representing an organization.
    
    Attributes:
        id: Unique company identifier
        name: Company name
        industry: Optional industry type
        departments: List of departments in company
    """
    id: str = Field(..., description="Unique company ID")
    name: str = Field(..., description="Company name")
    industry: Optional[str] = Field(None, description="Industry type")
    departments: List[str] = Field(default_factory=list, description="List of department IDs")
    
    model_config = ConfigDict(use_enum_values=True)


# ============================================================================
# Customer Models
# ============================================================================

class CustomerInfo(BaseModel):
    """
    Customer information model.
    
    Attributes:
        name: Customer's full name
        email: Customer's email address
        phone: Customer's phone number
        company_id: Optional company ID
    """
    name: str = Field(..., min_length=2, max_length=255, description="Customer name")
    email: EmailStr = Field(..., description="Customer email address")
    phone: str = Field(..., min_length=10, max_length=20, description="Customer phone")
    company_id: Optional[str] = Field(None, description="Associated company ID")
    
    @field_validator('name', mode='before')
    def validate_name(cls, v):
        """Validate customer name"""
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()
    
    @field_validator('phone', mode='before')
    def validate_phone(cls, v):
        """Validate phone number format (basic validation)"""
        # Remove common formatting characters
        cleaned = ''.join(c for c in v if c.isdigit() or c in '+-.')
        if len([c for c in cleaned if c.isdigit()]) < 10:
            raise ValueError('Phone number must have at least 10 digits')
        return v


# ============================================================================
# Ticket Models
# ============================================================================

class TicketData(BaseModel):
    """
    Ticket data model for creating new support tickets.
    
    Attributes:
        customer_name: Name of customer
        customer_email: Email of customer
        customer_phone: Phone of customer
        department_id: ID of support department
        title: Brief ticket title/summary
        description: Detailed description of issue
        priority: Urgency level (low, medium, high, critical)
        tags: Optional list of tags for categorization
        attachments: Optional attachment URLs
    """
    customer_name: str = Field(..., min_length=2, max_length=255, description="Customer name")
    customer_email: EmailStr = Field(..., description="Customer email")
    customer_phone: str = Field(..., min_length=10, max_length=20, description="Customer phone")
    department_id: str = Field(..., description="Support department ID")
    title: str = Field(..., min_length=5, max_length=255, description="Ticket title")
    description: str = Field(..., min_length=10, max_length=5000, description="Detailed description")
    priority: PriorityLevel = Field(default=PriorityLevel.MEDIUM, description="Ticket priority")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    attachments: List[str] = Field(default_factory=list, description="Attachment URLs")
    
    @field_validator('title', mode='before')
    def validate_title(cls, v):
        """Validate ticket title"""
        if not v.strip():
            raise ValueError('Title cannot be empty')
        return v.strip()
    
    @field_validator('description', mode='before')
    def validate_description(cls, v):
        """Validate ticket description"""
        if not v.strip():
            raise ValueError('Description cannot be empty')
        return v.strip()
    
    model_config = ConfigDict(use_enum_values=True)


class TicketResponse(BaseModel):
    """
    Response model when ticket is successfully created.
    
    Attributes:
        ticket_id: Unique ticket identifier
        reference_number: Customer-facing ticket reference number
        status: Current ticket status
        priority: Ticket priority level
        created_at: Timestamp when ticket was created
        assigned_to: Optional agent name/ID
    """
    ticket_id: str = Field(..., description="Unique ticket ID")
    reference_number: str = Field(..., description="Customer-facing reference number")
    status: TicketStatus = Field(..., description="Ticket status")
    priority: PriorityLevel = Field(..., description="Ticket priority")
    created_at: datetime = Field(..., description="Creation timestamp")
    assigned_to: Optional[str] = Field(None, description="Assigned agent")
    message: str = Field(default="Ticket created successfully", description="Response message")
    
    model_config = ConfigDict(use_enum_values=True, json_encoders={datetime: lambda v: v.isoformat()})


# ============================================================================
# API Error Models
# ============================================================================

class APIErrorDetail(BaseModel):
    """
    Error detail from API response.
    
    Attributes:
        code: Error code
        message: Error message
        field: Optional field that caused the error
    """
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    field: Optional[str] = Field(None, description="Field with error")


class APIErrorResponse(BaseModel):
    """
    Error response from API.
    
    Attributes:
        success: Always False for errors
        error: Error details
        errors: Optional list of multiple errors
        request_id: Optional request tracking ID
    """
    success: bool = Field(default=False, description="Success flag")
    error: Optional[APIErrorDetail] = Field(None, description="Primary error")
    errors: Optional[List[APIErrorDetail]] = Field(None, description="Multiple errors")
    request_id: Optional[str] = Field(None, description="Request tracking ID")


# ============================================================================
# API Success Response Models
# ============================================================================

class APISuccessResponse(BaseModel):
    """
    Generic success response from API.
    
    Attributes:
        success: Always True for success
        data: Response data
        message: Optional message
        request_id: Optional request tracking ID
    """
    success: bool = Field(default=True, description="Success flag")
    data: Optional[Dict[str, Any]] = Field(None, description="Response data")
    message: Optional[str] = Field(None, description="Response message")
    request_id: Optional[str] = Field(None, description="Request tracking ID")


class CompaniesResponse(BaseModel):
    """Response containing list of companies"""
    success: bool = Field(default=True)
    data: List[Company] = Field(default_factory=list, description="List of companies")
    total: int = Field(default=0, description="Total companies count")


class DepartmentsResponse(BaseModel):
    """Response containing list of departments"""
    success: bool = Field(default=True)
    data: List[Department] = Field(default_factory=list, description="List of departments")
    total: int = Field(default=0, description="Total departments count")


# ============================================================================
# Request Models
# ============================================================================

class CreateTicketRequest(BaseModel):
    """
    Request model for creating a ticket.
    Maps voice input to API request format.
    
    Attributes:
        customer: Customer information
        ticket: Ticket details
    """
    customer: CustomerInfo = Field(..., description="Customer information")
    ticket: TicketData = Field(..., description="Ticket details")
    
    model_config = ConfigDict(use_enum_values=True)


# ============================================================================
# Pagination Models
# ============================================================================

class PaginationParams(BaseModel):
    """
    Pagination parameters for list endpoints.
    
    Attributes:
        page: Page number (1-indexed)
        limit: Items per page
        offset: Total items to skip
    """
    page: int = Field(default=1, ge=1, description="Page number")
    limit: int = Field(default=20, ge=1, le=100, description="Items per page")
    
    @property
    def offset(self) -> int:
        """Calculate offset from page number"""
        return (self.page - 1) * self.limit


class PaginatedResponse(BaseModel):
    """
    Generic paginated response.
    
    Attributes:
        success: Success flag
        data: List of items
        pagination: Pagination info
    """
    success: bool = Field(default=True)
    data: List[Dict[str, Any]] = Field(default_factory=list, description="List data")
    pagination: Dict[str, int] = Field(
        default_factory=dict,
        description="Pagination info (page, limit, total)"
    )


# ============================================================================
# Conversation Models (for agent)
# ============================================================================

class ConversationMessage(BaseModel):
    """
    A message in the conversation.
    
    Attributes:
        role: Who sent message (user, agent, system)
        content: Message content
        timestamp: When message was sent
    """
    role: str = Field(..., description="Message sender role")
    content: str = Field(..., description="Message content")
    timestamp: datetime = Field(default_factory=datetime.now, description="Timestamp")


class ConversationContext(BaseModel):
    """
    Context for ongoing conversation.
    
    Attributes:
        conversation_id: Unique conversation identifier
        customer_info: Collected customer information
        ticket_draft: Draft ticket being built
        stage: Current conversation stage
        messages: Conversation history
    """
    conversation_id: str = Field(..., description="Unique conversation ID")
    customer_info: Optional[CustomerInfo] = Field(None, description="Collected customer info")
    ticket_draft: Optional[TicketData] = Field(None, description="Draft ticket")
    stage: str = Field(
        default="greeting",
        description="Current stage (greeting, collection, confirmation, etc)"
    )
    messages: List[ConversationMessage] = Field(
        default_factory=list,
        description="Conversation history"
    )
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


# ============================================================================
# Call Logging Models
# ============================================================================

class CallStatus(str, Enum):
    """Call status values"""
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class CallRecord(BaseModel):
    """
    Call record model for logging agent calls.
    
    Attributes:
        caller_name: Name of the caller/employee
        caller_job_number: Employee job number
        duration_seconds: Call duration in seconds
        status: Call status (completed, failed, cancelled, no_show)
        recording_url: AWS S3 URL to call recording
        transcript: Full conversation transcript
        ticket_id: Optional reference to created ticket
        call_id: Unique call identifier
        created_at: When the call started
        ended_at: When the call ended
        metadata: Additional call metadata (STT confidence, etc.)
    """
    caller_name: str = Field(..., description="Name of the caller")
    caller_job_number: str = Field(..., description="Employee job number")
    duration_seconds: int = Field(..., ge=0, description="Call duration in seconds")
    status: CallStatus = Field(..., description="Call status")
    recording_url: Optional[str] = Field(None, description="AWS S3 URL to recording")
    transcript: str = Field(..., description="Full call transcript")
    ticket_id: Optional[str] = Field(None, description="Associated ticket ID if created")
    call_id: str = Field(default_factory=lambda: f"call_{datetime.now().timestamp()}", description="Unique call ID")
    created_at: datetime = Field(default_factory=datetime.now, description="Call start time")
    ended_at: Optional[datetime] = Field(None, description="Call end time")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    model_config = ConfigDict(use_enum_values=True)


class CallResponse(BaseModel):
    """
    Response model for call creation.
    
    Attributes:
        call_id: Unique call identifier
        status: HTTP status or operation status
        message: Status message
        ticket_id: Associated ticket ID if created
    """
    call_id: str = Field(..., description="Call ID")
    status: str = Field(..., description="Operation status")
    message: str = Field(..., description="Response message")
    ticket_id: Optional[str] = Field(None, description="Associated ticket ID")
    recording_url: Optional[str] = Field(None, description="Recording URL")
    
    model_config = ConfigDict(use_enum_values=True)


# ============================================================================
# Validation Utilities
# ============================================================================

def validate_ticket_data(data: dict) -> TicketData:
    """
    Validate and create TicketData from dictionary.
    
    Args:
        data: Dictionary with ticket information
        
    Returns:
        Validated TicketData object
        
    Raises:
        ValueError: If data is invalid
    """
    try:
        return TicketData(**data)
    except Exception as e:
        raise ValueError(f"Invalid ticket data: {str(e)}")


def validate_customer_info(data: dict) -> CustomerInfo:
    """
    Validate and create CustomerInfo from dictionary.
    
    Args:
        data: Dictionary with customer information
        
    Returns:
        Validated CustomerInfo object
        
    Raises:
        ValueError: If data is invalid
    """
    try:
        return CustomerInfo(**data)
    except Exception as e:
        raise ValueError(f"Invalid customer data: {str(e)}")


# Example usage
if __name__ == "__main__":
    # Example customer
    customer = CustomerInfo(
        name="John Doe",
        email="john@example.com",
        phone="+1-555-123-4567"
    )
    print(f"Customer: {customer.dict()}")
    
    # Example ticket
    ticket = TicketData(
        customer_name="John Doe",
        customer_email="john@example.com",
        customer_phone="+1-555-123-4567",
        department_id="support-001",
        title="Cannot login to account",
        description="I've been unable to log into my account for the past 2 hours. I keep getting an error message.",
        priority=PriorityLevel.HIGH
    )
    print(f"\nTicket: {ticket.dict()}")
    
    # Example response
    response = TicketResponse(
        ticket_id="TKT-12345",
        reference_number="REF-789012",
        status=TicketStatus.OPEN,
        priority=PriorityLevel.HIGH,
        created_at=datetime.now()
    )
    print(f"\nResponse: {response.dict()}")
