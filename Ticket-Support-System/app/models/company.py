from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Company(Base):
    """Company model for organizing departments and users"""
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), unique=True, index=True, nullable=False)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    departments = relationship("Department", back_populates="company", cascade="all, delete-orphan")
    users = relationship("User", back_populates="company")
    
    def __repr__(self):
        return f"<Company(id={self.id}, name={self.name})>"


class Department(Base):
    """Department model for organizing users within a company"""
    __tablename__ = "departments"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    company_id = Column(Integer, ForeignKey("companies.id", ondelete="CASCADE"), nullable=False, index=True)
    description = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="departments")
    users = relationship("User", back_populates="department_obj")
    
    # Indexes
    __table_args__ = (
        Index('idx_company_name', 'company_id', 'name'),
    )
    
    def __repr__(self):
        return f"<Department(id={self.id}, name={self.name}, company_id={self.company_id})>"
