from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class DepartmentBase(BaseModel):
    """Base department schema"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)


class DepartmentCreate(DepartmentBase):
    """Schema for creating a department"""
    company_id: int


class DepartmentResponse(DepartmentBase):
    """Schema for department response"""
    id: int
    company_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class CompanyBase(BaseModel):
    """Base company schema"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=500)


class CompanyCreate(CompanyBase):
    """Schema for creating a company"""
    pass


class CompanyResponse(CompanyBase):
    """Schema for company response"""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class CompanyWithDepartments(CompanyResponse):
    """Company response with departments"""
    departments: List[DepartmentResponse] = []
