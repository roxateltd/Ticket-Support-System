from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """Base user schema"""
    username: str = Field(..., min_length=3, max_length=255)
    email: str = Field(..., description="Valid email address")
    role: str = Field(default="Agent", description="Role: Agent, Supervisor, Admin")
    company_id: int = Field(..., description="Company ID the user belongs to")
    department_id: int = Field(..., description="Department ID within the company")


class UserCreate(UserBase):
    """Schema for creating a new user"""
    password: str = Field(..., min_length=8, description="Password must be at least 8 characters")


class UserResponse(UserBase):
    """Schema for user response"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login"""
    username: str
    password: str


class Token(BaseModel):
    """Schema for JWT token"""
    access_token: str
    token_type: str
    user: UserResponse


class APIKeyResponse(BaseModel):
    """Schema for API key response"""
    api_key: str = Field(..., description="The generated API key (shown only once)")
    message: str = Field(default="Keep this API key safe and never share it")


class APIKeyStatus(BaseModel):
    """Schema for API key status"""
    has_api_key: bool = Field(..., description="Whether user has an active API key")
    created_at: Optional[datetime] = Field(None, description="When the API key was created")

