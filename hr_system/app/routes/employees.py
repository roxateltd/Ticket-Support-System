from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from typing import List, Optional
from app.database import get_db
from app.models import Employee, HRUser, Ticket
from app.schemas import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.utils.permissions import require_hr_or_admin, get_current_user
from app.utils.security import get_password_hash
import uuid

router = APIRouter()

@router.post("/", response_model=EmployeeResponse)
async def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    # Check if job_number already exists
    existing_employee = db.query(Employee).filter(Employee.job_number == employee.job_number).first()
    if existing_employee:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Job number already exists",
        )

    # Check if email already exists
    existing_email = db.query(Employee).filter(Employee.email == employee.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists",
        )

    # Create new employee
    employee_data = employee.model_dump()
    
    # Hash the password if provided
    if employee_data.get('password'):
        employee_data['password'] = get_password_hash(employee_data['password'])
    
    db_employee = Employee(**employee_data)
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee

@router.get("/")
async def read_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    query = db.query(Employee)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            or_(
                Employee.first_name.ilike(search_filter),
                Employee.last_name.ilike(search_filter),
                Employee.email.ilike(search_filter),
                Employee.job_number.ilike(search_filter),
                Employee.department.ilike(search_filter),
                Employee.position.ilike(search_filter)
            )
        )

    total = query.count()
    employees = query.offset(skip).limit(limit).all()
    return {
        "employees": employees,
        "total": total,
        "skip": skip,
        "limit": limit
    }

@router.get("/{employee_id}", response_model=EmployeeResponse)
async def read_employee(
    employee_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    # Employees can only view their own profile, HR/Admin can view any
    if current_user.role.value == "employee":
        # For employees, check if they are viewing their own profile
        # This assumes employees have a corresponding HRUser account
        # For now, we'll allow employees to view any employee (simplified)
        pass

    return employee

@router.put("/{employee_id}", response_model=EmployeeResponse)
async def update_employee(
    employee_id: uuid.UUID,
    employee_update: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    # Check email uniqueness if email is being updated
    if employee_update.email and employee_update.email != employee.email:
        existing_email = db.query(Employee).filter(Employee.email == employee_update.email).first()
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already exists",
            )
    
    # Check job_number uniqueness if job_number is being updated
    if employee_update.job_number and employee_update.job_number != employee.job_number:
        existing_job = db.query(Employee).filter(Employee.job_number == employee_update.job_number).first()
        if existing_job:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Job number already exists",
            )

    # Update employee fields
    update_data = employee_update.model_dump(exclude_unset=True)
    
    # Hash password if provided
    if 'password' in update_data and update_data['password']:
        update_data['password'] = get_password_hash(update_data['password'])
    
    for field, value in update_data.items():
        setattr(employee, field, value)

    db.commit()
    db.refresh(employee)
    return employee

@router.delete("/{employee_id}")
async def delete_employee(
    employee_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(require_hr_or_admin)
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    # Soft delete by setting is_active to False
    employee.is_active = False
    db.commit()

    return {"message": "Employee deactivated successfully"}

@router.get("/me/profile", response_model=EmployeeResponse)
async def read_my_profile(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    # Find employee by matching email with current user
    employee = db.query(Employee).filter(
        Employee.email == current_user.email,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found",
        )
    return employee

@router.get("/me/dashboard")
async def get_employee_dashboard(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get employee's personal dashboard data"""
    # Get employee's profile by matching email
    employee = db.query(Employee).filter(
        Employee.email == current_user.email,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found",
        )

    # Get employee's tickets statistics
    total_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False
    ).count()

    open_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False,
        Ticket.status == 'open'
    ).count()

    in_progress_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False,
        Ticket.status == 'in_progress'
    ).count()

    resolved_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False,
        Ticket.status == 'resolved'
    ).count()

    closed_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False,
        Ticket.status == 'closed'
    ).count()

    # Recent tickets (last 30 days)
    from datetime import datetime, timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=30)
    recent_tickets = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False,
        Ticket.created_at >= cutoff_date
    ).order_by(Ticket.created_at.desc()).limit(5).all()

    return {
        "profile": employee,
        "statistics": {
            "total_tickets": total_tickets,
            "open_tickets": open_tickets,
            "in_progress_tickets": in_progress_tickets,
            "resolved_tickets": resolved_tickets,
            "closed_tickets": closed_tickets
        },
        "recent_tickets": recent_tickets
    }

@router.get("/me/tickets")
async def get_my_tickets(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    ticket_status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get employee's own tickets with filtering"""
    # Get employee's profile by matching email
    employee = db.query(Employee).filter(
        Employee.email == current_user.email,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found",
        )

    query = db.query(Ticket).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False
    )

    if ticket_status:
        query = query.filter(Ticket.status == ticket_status)

    total = query.count()
    tickets = query.order_by(Ticket.created_at.desc()).offset(skip).limit(limit).all()

    return {
        "total": total,
        "tickets": tickets,
        "skip": skip,
        "limit": limit
    }

@router.get("/me/ticket/{ticket_id}")
async def get_my_ticket_detail(
    ticket_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get detailed view of employee's own ticket"""
    # Get employee's profile by matching email
    employee = db.query(Employee).filter(
        Employee.email == current_user.email,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found",
        )

    ticket = db.query(Ticket).filter(
        Ticket.id == ticket_id,
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False
    ).first()

    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found or access denied",
        )

    return ticket

@router.get("/me/statistics")
async def get_employee_statistics(
    db: Session = Depends(get_db),
    current_user: HRUser = Depends(get_current_user)
):
    """Get detailed statistics for employee dashboard"""
    # Get employee's profile by matching email
    employee = db.query(Employee).filter(
        Employee.email == current_user.email,
        Employee.is_active == True
    ).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found",
        )

    # Ticket statistics
    ticket_stats = db.query(
        Ticket.status,
        func.count(Ticket.id).label('count')
    ).filter(
        Ticket.created_by_id == employee.id,
        Ticket.is_deleted == False
    ).group_by(Ticket.status).all()

    # Monthly ticket creation trend (last 6 months)
    from datetime import datetime, timedelta
    six_months_ago = datetime.utcnow() - timedelta(days=180)

    # Use strftime for SQLite compatibility (PostgreSQL would use date_trunc)
    try:
        # Try PostgreSQL date_trunc first
        monthly_stats = db.query(
            func.date_trunc('month', Ticket.created_at).label('month'),
            func.count(Ticket.id).label('count')
        ).filter(
            Ticket.created_by_id == employee.id,
            Ticket.is_deleted == False,
            Ticket.created_at >= six_months_ago
        ).group_by(func.date_trunc('month', Ticket.created_at)).order_by('month').all()
    except:
        # Fallback to SQLite strftime
        monthly_stats = db.query(
            func.strftime('%Y-%m', Ticket.created_at).label('month'),
            func.count(Ticket.id).label('count')
        ).filter(
            Ticket.created_by_id == employee.id,
            Ticket.is_deleted == False,
            Ticket.created_at >= six_months_ago
        ).group_by(func.strftime('%Y-%m', Ticket.created_at)).order_by('month').all()

    # Average resolution time (for resolved tickets)
    try:
        # Try PostgreSQL extract function
        avg_resolution_time = db.query(
            func.avg(
                func.extract('epoch', Ticket.updated_at - Ticket.created_at) / 86400
            )
        ).filter(
            Ticket.created_by_id == employee.id,
            Ticket.is_deleted == False,
            Ticket.status == 'resolved'
        ).scalar()
    except:
        # For SQLite, skip this calculation for now
        avg_resolution_time = None

    return {
        "ticket_stats": [{"status": status, "count": count} for status, count in ticket_stats],
        "monthly_stats": [{"month": str(month), "count": count} for month, count in monthly_stats],
        "average_resolution_days": float(avg_resolution_time) if avg_resolution_time else None,
        "total_tickets": sum(count for _, count in ticket_stats)
    }