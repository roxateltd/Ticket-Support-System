from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Ticket(Base):
    """Ticket model for support tickets"""
    __tablename__ = "tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    department = Column(String(50), nullable=False, index=True)
    description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, index=True, default="Open")  # Open, In Progress, Resolved, Closed
    customer_name = Column(String(255), nullable=False, index=True)
    phone_number = Column(String(20), nullable=False, index=True)
    email = Column(String(255), nullable=True)
    priority = Column(String(20), nullable=False, default="Medium")  # Low, Medium, High, Urgent
    assigned_agent = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    agent = relationship("User", back_populates="assigned_tickets", foreign_keys=[assigned_agent])
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_ticket_id', 'id'),
        Index('idx_phone_status', 'phone_number', 'status'),
        Index('idx_department_status', 'department', 'status'),
    )
    
    def __repr__(self):
        return f"<Ticket(id={self.id}, title={self.title}, status={self.status})>"
