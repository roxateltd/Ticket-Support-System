from sqlalchemy import Column, String, DateTime, Integer, Text, ForeignKey, Boolean, UUID
from sqlalchemy.orm import relationship
from app.database import Base
import uuid
from datetime import datetime

class Call(Base):
    __tablename__ = "calls"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    caller_name = Column(String(255), nullable=False)
    caller_job_number = Column(String(50), nullable=False)
    agent_id = Column(UUID(as_uuid=True), ForeignKey('hr_users.id'), nullable=True)
    ticket_id = Column(UUID(as_uuid=True), ForeignKey('tickets.id'), nullable=True)
    
    # Call details
    call_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    duration_seconds = Column(Integer, default=0)
    transcript = Column(Text, nullable=True)
    recording_url = Column(String(500), nullable=True)
    
    # Status
    status = Column(String(50), default="completed")  # incoming, answered, missed, completed
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent = relationship("HRUser", foreign_keys=[agent_id])
    ticket = relationship("Ticket", foreign_keys=[ticket_id])
