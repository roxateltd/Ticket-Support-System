from fastapi import APIRouter, Depends, status, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketStatusUpdate, TicketResponse, TicketListResponse
from app.services.ticket_service import TicketService
from app.utils.logger import logger
from typing import Optional

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


@router.post("", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(ticket_data: TicketCreate, db: Session = Depends(get_db)):
    """Create a new support ticket"""
    try:
        ticket = TicketService.create_ticket(db, ticket_data)
        return ticket
    except Exception as e:
        logger.error(f"Error creating ticket: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=TicketListResponse)
async def list_tickets(
    skip: int = 0,
    limit: int = 10,
    status: Optional[str] = None,
    department: Optional[str] = None,
    priority: Optional[str] = None,
    search: Optional[str] = None,
    user_department: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all tickets with filtering and pagination
    
    If user_department is provided, only tickets from that department are returned.
    Otherwise, uses the optional department filter parameter.
    """
    try:
        if limit > 100:
            limit = 100
        
        # If user_department is provided, filter by that instead of department param
        if user_department:
            tickets, total = TicketService.list_tickets_by_department(
                db=db,
                user_department=user_department,
                skip=skip,
                limit=limit,
                status=status,
                priority=priority,
                search=search
            )
        else:
            tickets, total = TicketService.list_tickets(
                db=db,
                skip=skip,
                limit=limit,
                status=status,
                department=department,
                priority=priority,
                search=search
            )
        
        page = (skip // limit) + 1 if limit > 0 else 1
        
        return TicketListResponse(
            total=total,
            page=page,
            page_size=limit,
            tickets=tickets
        )
    except Exception as e:
        logger.error(f"Error listing tickets: {str(e)}")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Get ticket details by ID"""
    try:
        ticket = TicketService.get_ticket(db, ticket_id)
        return ticket
    except Exception as e:
        logger.error(f"Error fetching ticket {ticket_id}: {str(e)}")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")


@router.put("/{ticket_id}", response_model=TicketResponse)
async def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db)
):
    """Update ticket details"""
    try:
        ticket = TicketService.update_ticket(db, ticket_id, ticket_data)
        return ticket
    except Exception as e:
        logger.error(f"Error updating ticket {ticket_id}: {str(e)}")
        if "not found" in str(e).lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{ticket_id}/status", response_model=TicketResponse)
async def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    db: Session = Depends(get_db)
):
    """Update ticket status"""
    try:
        ticket = TicketService.update_ticket_status(db, ticket_id, status_data)
        return ticket
    except Exception as e:
        logger.error(f"Error updating ticket status {ticket_id}: {str(e)}")
        if "not found" in str(e).lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        if "invalid" in str(e).lower():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{ticket_id}", status_code=status.HTTP_200_OK)
async def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    """Close/delete a ticket"""
    try:
        result = TicketService.delete_ticket(db, ticket_id)
        return result
    except Exception as e:
        logger.error(f"Error deleting ticket {ticket_id}: {str(e)}")
        if "not found" in str(e).lower():
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
