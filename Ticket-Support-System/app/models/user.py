from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """User model for call center agents and admins"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False, default="Agent")  # Agent, Supervisor, Admin
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False, index=True)
    api_key = Column(String(255), unique=True, index=True, nullable=True)  # Optional API key for programmatic access
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    company = relationship("Company", back_populates="users")
    department_obj = relationship("Department", back_populates="users")
    assigned_tickets = relationship("Ticket", back_populates="agent", foreign_keys="Ticket.assigned_agent")
    
    def __repr__(self):
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"
