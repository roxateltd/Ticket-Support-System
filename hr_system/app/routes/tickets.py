from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from typing import List, Optional
from app.database import get_db
from app.models import Ticket, HRUser, Employee
from app.schemas import TicketCreate, TicketUpdate, TicketResponse, TicketStatus, TicketPriority
from app.utils.permissions import require_hr_or_admin, get_current_user
from pydantic import BaseModel
import uuid
from datetime import datetime

router = APIRouter()

class LogEntry(BaseModel):
    message: str

class LogResponse(BaseModel):
    id: str
    ticket_id: str
    user_name: str
    message: str
    created_at: datetime

    class Config:
        from_attributes = True

def validate_status_transition(current_status: TicketStatus, new_status: TicketStatus):
    """Validate ticket status transitions"""
    valid_transitions = {
        TicketStatus.OPEN: [TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, TicketStatus.CLOSED],
        TicketStatus.IN_PROGRESS: [TicketStatus.RESOLVED, TicketStatus.CLOSED],
        TicketStatus.RESOLVED: [TicketStatus.CLOSED],
        TicketStatus.CLOSED: []  # Closed tickets cannot be reopened
    }

    if new_status not in valid_transitions.get(current_status, []):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition from {current_status.value} to {new_status.value}",
        )

@router.post("/", response_model=TicketResponse)
async def create_ticket(
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Create a new ticket for the current user"""
    # For employees, use their own ID; for HR/Admin, they need to be linked to an employee
    if current_user.role.value == "employee":
        # Find the corresponding employee record by email (user and employee have same email)
        employee = db.query(Employee).filter(Employee.email == current_user.email).first()
        if not employee:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Employee record not found with email '{current_user.email}'",
            )
        created_by_id = employee.id
    else:
        # HR/Admin can create tickets - look up employee by job_number if provided
        if ticket.job_number:
            employee = db.query(Employee).filter(Employee.job_number == ticket.job_number).first()
            if not employee:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Employee with job number '{ticket.job_number}' not found",
                )
        else:
            # If no job_number provided, get the first employee
            employee = db.query(Employee).first()
            if not employee:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No employees found in system",
                )
        created_by_id = employee.id

    # Create new ticket with employee info
    db_ticket = Ticket(
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority,
        created_by_id=created_by_id,
        status=TicketStatus.OPEN,
        job_number=employee.job_number,
        name=f"{employee.first_name} {employee.last_name}",
        department=employee.department
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

@router.post("/employee/{employee_id}", response_model=TicketResponse)
async def create_ticket_for_employee(
    employee_id: uuid.UUID,
    ticket: TicketCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    # Verify that the employee exists
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    # Create new ticket with employee info
    db_ticket = Ticket(
        title=ticket.title,
        description=ticket.description,
        priority=ticket.priority,
        created_by_id=employee_id,
        assigned_to_id=current_user.id,  # Assign to current HR user
        job_number=employee.job_number,
        name=f"{employee.first_name} {employee.last_name}",
        department=employee.department
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

@router.get("/")
async def read_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[TicketStatus] = None,
    priority: Optional[TicketPriority] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    query = db.query(Ticket).filter(Ticket.is_deleted == False)

    # Role-based filtering
    if current_user.role.value == "employee":
        # Employees can only see their own tickets
        # Find employee by email to get their ID
        employee = db.query(Employee).filter(Employee.email == current_user.email).first()
        if employee:
            query = query.filter(Ticket.created_by_id == employee.id)
    # HR and Admin can see all tickets

    # Apply filters
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)

    # Search functionality
    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Ticket.title.ilike(search_filter),
                Ticket.description.ilike(search_filter)
            )
        )

    total = query.count()
    tickets = query.offset(skip).limit(limit).all()
    return {
        "tickets": tickets,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{ticket_id}/logs")
async def get_ticket_logs(
    ticket_id: str,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get logs for a specific ticket"""
    try:
        ticket_uuid = uuid.UUID(ticket_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ticket ID")
    
    ticket = db.query(Ticket).filter(Ticket.id == ticket_uuid).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    
    # Check if user has access to this ticket
    if current_user.role.value == "employee" and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    # Get logs from ticket's logs field (stored as JSON or in a separate logs structure)
    logs = ticket.logs if hasattr(ticket, 'logs') and ticket.logs else []
    
    return {
        "ticket_id": str(ticket_uuid),
        "logs": logs
    }

@router.post("/{ticket_id}/logs")
async def add_ticket_log(
    ticket_id: str,
    log: LogEntry,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Add a log entry to a ticket"""
    try:
        ticket_uuid = uuid.UUID(ticket_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid ticket ID")
    
    ticket = db.query(Ticket).filter(Ticket.id == ticket_uuid).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
    
    # Check if user has access to add logs
    if current_user.role.value == "employee" and ticket.created_by_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
    
    # Create new log entry
    new_log = {
        "id": str(uuid.uuid4()),
        "ticket_id": str(ticket_uuid),
        "user_name": f"{current_user.username}",
        "message": log.message,
        "created_at": datetime.utcnow().isoformat()
    }
    
    # Initialize logs if not exists
    if not hasattr(ticket, 'logs') or not ticket.logs:
        ticket.logs = []
    
    # Add new log
    if isinstance(ticket.logs, list):
        ticket.logs.append(new_log)
    else:
        ticket.logs = [new_log]
    
    db.commit()
    db.refresh(ticket)
    
    return {
        "message": "Log added successfully",
        "log": new_log
    }

@router.get("/{ticket_id}", response_model=TicketResponse)
async def read_ticket(
    ticket_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    ticket = db.query(Ticket).filter(
        and_(Ticket.id == ticket_id, Ticket.is_deleted == False)
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    # Check permissions
    if current_user.role.value == "employee" and ticket.created_by_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this ticket",
        )

    return ticket

@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: uuid.UUID,
    ticket_update: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    ticket = db.query(Ticket).filter(
        and_(Ticket.id == ticket_id, Ticket.is_deleted == False)
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    # Validate status transition if status is being updated
    if ticket_update.status and ticket_update.status != ticket.status:
        validate_status_transition(ticket.status, ticket_update.status)

    # Update ticket fields
    update_data = ticket_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(ticket, field, value)

    db.commit()
    db.refresh(ticket)
    return ticket

@router.delete("/{ticket_id}")
async def delete_ticket(
    ticket_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    ticket = db.query(Ticket).filter(
        and_(Ticket.id == ticket_id, Ticket.is_deleted == False)
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found",
        )

    # Soft delete
    ticket.soft_delete()
    db.commit()

    return {"message": "Ticket deleted successfully"}

@router.get("/my/tickets", response_model=List[TicketResponse])
async def read_my_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[TicketStatus] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get tickets for the current user (if employee) or assigned tickets (if HR)"""
    query = db.query(Ticket).filter(Ticket.is_deleted == False)

    if current_user.role.value == "employee":
        query = query.filter(Ticket.created_by_id == current_user.id)
    else:
        # HR/Admin see tickets assigned to them
        query = query.filter(Ticket.assigned_to_id == current_user.id)

    if status:
        query = query.filter(Ticket.status == status)

    tickets = query.offset(skip).limit(limit).all()
    return tickets