from sqlalchemy import Column, String, DateTime, Text, Enum, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid
import enum
from app.database import Base

class TicketStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

class TicketPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    status = Column(Enum(TicketStatus), nullable=False, default=TicketStatus.OPEN)
    priority = Column(Enum(TicketPriority), nullable=False, default=TicketPriority.MEDIUM)
    
    # Additional info from the employee creating the ticket
    job_number = Column(String, nullable=True)
    name = Column(String, nullable=True)
    department = Column(String, nullable=True)

    # Foreign keys
    created_by_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    assigned_to_id = Column(UUID(as_uuid=True), ForeignKey("hr_users.id"), nullable=True)

    # Soft delete
    is_deleted = Column(Boolean, default=False, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Logs/Activity
    logs = Column(JSON, default=list, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    created_by = relationship("Employee", backref="created_tickets")
    assigned_to = relationship("HRUser", backref="assigned_tickets")

    def soft_delete(self):
        self.is_deleted = True
        self.deleted_at = func.now()