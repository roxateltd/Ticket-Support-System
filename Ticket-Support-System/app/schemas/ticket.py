from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional
from datetime import datetime


class TicketBase(BaseModel):
    """Base ticket schema with common fields"""
    title: str = Field(..., min_length=5, max_length=255, description="Short summary of the issue")
    department: str = Field(..., description="Department: Technical Support, Billing, Sales")
    description: str = Field(..., min_length=10, description="Detailed explanation of the issue")
    customer_name: str = Field(..., min_length=2, max_length=255, description="Customer name")
    phone_number: str = Field(..., min_length=10, max_length=20, description="Customer phone number")
    email: Optional[str] = Field(None, description="Customer email (optional)")
    priority: str = Field(default="Medium", description="Priority: Low, Medium, High, Urgent")
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v):
        allowed = ['Low', 'Medium', 'High', 'Urgent']
        if v not in allowed:
            raise ValueError(f'Priority must be one of {allowed}')
        return v
    
    @field_validator('department')
    @classmethod
    def validate_department(cls, v):
        allowed = ['Technical Support', 'Billing', 'Sales', 'General']
        if v not in allowed:
            raise ValueError(f'Department must be one of {allowed}')
        return v


class TicketCreate(TicketBase):
    """Schema for creating a new ticket"""
    pass


class TicketUpdate(BaseModel):
    """Schema for updating a ticket"""
    title: Optional[str] = Field(None, min_length=5, max_length=255)
    department: Optional[str] = Field(None)
    description: Optional[str] = Field(None, min_length=10)
    status: Optional[str] = Field(None)
    priority: Optional[str] = Field(None)
    assigned_agent: Optional[int] = Field(None)
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v):
        if v is None:
            return v
        allowed = ['Low', 'Medium', 'High', 'Urgent']
        if v not in allowed:
            raise ValueError(f'Priority must be one of {allowed}')
        return v
    
    @field_validator('department')
    @classmethod
    def validate_department(cls, v):
        if v is None:
            return v
        allowed = ['Technical Support', 'Billing', 'Sales', 'General']
        if v not in allowed:
            raise ValueError(f'Department must be one of {allowed}')
        return v
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        if v is None:
            return v
        allowed = ['Open', 'In Progress', 'Resolved', 'Closed']
        if v not in allowed:
            raise ValueError(f'Status must be one of {allowed}')
        return v


class TicketStatusUpdate(BaseModel):
    """Schema for updating only the status"""
    status: str = Field(..., description="New status: Open, In Progress, Resolved, Closed")
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v):
        allowed = ['Open', 'In Progress', 'Resolved', 'Closed']
        if v not in allowed:
            raise ValueError(f'Status must be one of {allowed}')
        return v


class TicketResponse(BaseModel):
    """Schema for ticket response - no validation for reading"""
    id: int
    title: str
    department: str
    description: str
    status: str
    customer_name: str
    phone_number: str
    email: Optional[str] = None
    priority: str
    assigned_agent: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class TicketListResponse(BaseModel):
    """Schema for ticket list with pagination"""
    total: int
    page: int
    page_size: int
    tickets: list[TicketResponse]
