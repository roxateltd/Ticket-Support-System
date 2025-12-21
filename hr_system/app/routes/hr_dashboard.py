from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional
from app.database import get_db
from app.models import Employee, Ticket, HRUser
from app.schemas import EmployeeResponse, TicketResponse
from app.utils.permissions import require_hr_or_admin
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/stats")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get overall dashboard statistics"""
    # Employee statistics
    total_employees = db.query(func.count(Employee.id)).filter(Employee.is_active == True).scalar()
    employees_by_department = db.query(
        Employee.department,
        func.count(Employee.id).label('count')
    ).filter(Employee.is_active == True).group_by(Employee.department).all()

    # Ticket statistics
    total_tickets = db.query(func.count(Ticket.id)).filter(Ticket.is_deleted == False).scalar()
    open_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.is_deleted == False,
        Ticket.status == 'open'
    ).scalar()
    in_progress_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.is_deleted == False,
        Ticket.status == 'in_progress'
    ).scalar()
    resolved_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.is_deleted == False,
        Ticket.status == 'resolved'
    ).scalar()
    closed_tickets = db.query(func.count(Ticket.id)).filter(
        Ticket.is_deleted == False,
        Ticket.status == 'closed'
    ).scalar()

    # Priority distribution
    priority_stats = db.query(
        Ticket.priority,
        func.count(Ticket.id).label('count')
    ).filter(Ticket.is_deleted == False).group_by(Ticket.priority).all()

    return {
        "employees": {
            "total": total_employees,
            "by_department": [{"department": dept, "count": count} for dept, count in employees_by_department]
        },
        "tickets": {
            "total": total_tickets,
            "open": open_tickets,
            "in_progress": in_progress_tickets,
            "resolved": resolved_tickets,
            "closed": closed_tickets,
            "by_priority": [{"priority": priority, "count": count} for priority, count in priority_stats]
        }
    }

@router.get("/tickets/status-distribution")
async def get_ticket_status_distribution(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get ticket status distribution for charts"""
    status_counts = db.query(
        Ticket.status,
        func.count(Ticket.id).label('count')
    ).filter(Ticket.is_deleted == False).group_by(Ticket.status).all()

    return [{"status": status, "count": count} for status, count in status_counts]

@router.get("/tickets/priority-distribution")
async def get_ticket_priority_distribution(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get ticket priority distribution for charts"""
    priority_counts = db.query(
        Ticket.priority,
        func.count(Ticket.id).label('count')
    ).filter(Ticket.is_deleted == False).group_by(Ticket.priority).all()

    return [{"priority": priority, "count": count} for priority, count in priority_counts]

@router.get("/employees/overview")
async def get_employees_overview(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    department: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get employees overview with filtering"""
    query = db.query(Employee).filter(Employee.is_active == True)

    if department:
        query = query.filter(Employee.department == department)

    total = query.count()
    employees = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "employees": employees,
        "skip": skip,
        "limit": limit
    }

@router.get("/tickets/recent")
async def get_recent_tickets(
    days: int = Query(7, ge=1, le=90),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get recent tickets within specified days"""
    cutoff_date = datetime.utcnow() - timedelta(days=days)

    tickets = db.query(Ticket).filter(
        Ticket.is_deleted == False,
        Ticket.created_at >= cutoff_date
    ).order_by(desc(Ticket.created_at)).limit(limit).all()

    return tickets

@router.get("/tickets/management-table")
async def get_ticket_management_table(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to: Optional[str] = None,
    sort_by: str = Query("created_at", regex="^(created_at|updated_at|priority|status)$"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get tickets for management table with sorting and filtering"""
    query = db.query(Ticket).filter(Ticket.is_deleted == False)

    # Apply filters
    if status:
        query = query.filter(Ticket.status == status)
    if priority:
        query = query.filter(Ticket.priority == priority)
    if assigned_to:
        query = query.filter(Ticket.assigned_to_id == assigned_to)

    # Apply sorting
    sort_column = getattr(Ticket, sort_by)
    if sort_order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(sort_column)

    total = query.count()
    tickets = query.offset(skip).limit(limit).all()

    return {
        "total": total,
        "tickets": tickets,
        "skip": skip,
        "limit": limit,
        "sort_by": sort_by,
        "sort_order": sort_order
    }

@router.get("/departments")
async def get_departments_list(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get list of all departments"""
    departments = db.query(Employee.department).filter(
        Employee.is_active == True
    ).distinct().all()

    return [dept[0] for dept in departments if dept[0]]

@router.get("/hr-users")
async def get_hr_users_list(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    """Get list of HR users for assignment"""
    hr_users = db.query(HRUser).filter(
        HRUser.is_active == True,
        HRUser.role.in_(['hr', 'admin'])
    ).all()

    return [{"id": user.id, "username": user.username, "email": user.email} for user in hr_users]