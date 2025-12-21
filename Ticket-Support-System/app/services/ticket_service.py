from sqlalchemy.orm import Session
from sqlalchemy import desc, and_, or_
from app.models.ticket import Ticket
from app.schemas.ticket import TicketCreate, TicketUpdate, TicketStatusUpdate
from app.utils.exceptions import TicketNotFoundError, InvalidStatusTransitionError
from app.utils.logger import logger
from typing import Optional
from datetime import datetime


class TicketService:
    """Service layer for ticket operations"""
    
    # Valid status transitions
    VALID_TRANSITIONS = {
        "Open": ["In Progress", "Closed"],
        "In Progress": ["Resolved", "Closed"],
        "Resolved": ["Closed"],
        "Closed": []
    }
    
    @staticmethod
    def create_ticket(db: Session, ticket_data: TicketCreate) -> Ticket:
        """Create a new ticket"""
        try:
            db_ticket = Ticket(
                title=ticket_data.title,
                department=ticket_data.department,
                description=ticket_data.description,
                status="Open",
                customer_name=ticket_data.customer_name,
                phone_number=ticket_data.phone_number,
                email=ticket_data.email,
                priority=ticket_data.priority
            )
            db.add(db_ticket)
            db.commit()
            db.refresh(db_ticket)
            logger.info(f"Ticket created: ID={db_ticket.id}, Title={db_ticket.title}")
            return db_ticket
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating ticket: {str(e)}")
            raise
    
    @staticmethod
    def get_ticket(db: Session, ticket_id: int) -> Ticket:
        """Get a ticket by ID"""
        try:
            ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
            if not ticket:
                logger.warning(f"Ticket not found: ID={ticket_id}")
                raise TicketNotFoundError(ticket_id)
            return ticket
        except Exception as e:
            if isinstance(e, TicketNotFoundError):
                raise
            logger.error(f"Error fetching ticket {ticket_id}: {str(e)}")
            raise
    
    @staticmethod
    def list_tickets(
        db: Session,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        department: Optional[str] = None,
        priority: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[list[Ticket], int]:
        """List tickets with filtering and pagination"""
        try:
            query = db.query(Ticket)
            
            if status:
                query = query.filter(Ticket.status == status)
            if department:
                query = query.filter(Ticket.department == department)
            if priority:
                query = query.filter(Ticket.priority == priority)
            if search:
                query = query.filter(
                    or_(
                        Ticket.phone_number.ilike(f"%{search}%"),
                        Ticket.title.ilike(f"%{search}%"),
                        Ticket.customer_name.ilike(f"%{search}%")
                    )
                )
            
            # Get total count
            total = query.count()
            
            # Get paginated results
            tickets = query.order_by(desc(Ticket.created_at)).offset(skip).limit(limit).all()
            
            logger.info(f"Retrieved {len(tickets)} tickets (total: {total})")
            return tickets, total
        except Exception as e:
            logger.error(f"Error listing tickets: {str(e)}")
            raise
    
    @staticmethod
    def list_tickets_by_department(
        db: Session,
        user_department: str,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[list[Ticket], int]:
        """List tickets filtered by user's department"""
        try:
            query = db.query(Ticket).filter(Ticket.department == user_department)
            
            if status:
                query = query.filter(Ticket.status == status)
            if priority:
                query = query.filter(Ticket.priority == priority)
            if search:
                query = query.filter(
                    or_(
                        Ticket.phone_number.ilike(f"%{search}%"),
                        Ticket.title.ilike(f"%{search}%"),
                        Ticket.customer_name.ilike(f"%{search}%")
                    )
                )
            
            # Get total count
            total = query.count()
            
            # Get paginated results
            tickets = query.order_by(desc(Ticket.created_at)).offset(skip).limit(limit).all()
            
            logger.info(f"Retrieved {len(tickets)} tickets for department '{user_department}' (total: {total})")
            return tickets, total
        except Exception as e:
            logger.error(f"Error listing tickets by department: {str(e)}")
            raise
    
    @staticmethod
    def update_ticket(db: Session, ticket_id: int, ticket_data: TicketUpdate) -> Ticket:
        """Update a ticket"""
        try:
            ticket = TicketService.get_ticket(db, ticket_id)
            
            # Update only provided fields
            update_data = ticket_data.dict(exclude_unset=True)
            
            # For closed tickets, completely ignore status updates
            # Closed tickets cannot transition to any other state
            if ticket.status == 'Closed':
                update_data.pop('status', None)  # Remove status from update data
            elif 'status' in update_data and update_data['status']:
                # For non-closed tickets, validate the transition
                new_status = update_data['status']
                current_status = ticket.status
                
                # Only validate if status is actually changing
                if new_status != current_status:
                    # Check if transition is valid
                    if new_status not in TicketService.VALID_TRANSITIONS.get(current_status, []):
                        logger.warning(f"Invalid status transition: {current_status} -> {new_status}")
                        raise InvalidStatusTransitionError(current_status, new_status)
            
            for field, value in update_data.items():
                if value is not None:  # Only update non-None values
                    setattr(ticket, field, value)
            
            ticket.updated_at = datetime.utcnow()
            
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            logger.info(f"Ticket updated: ID={ticket_id}")
            return ticket
        except Exception as e:
            db.rollback()
            if isinstance(e, TicketNotFoundError):
                raise
            logger.error(f"Error updating ticket {ticket_id}: {str(e)}")
            raise
    
    @staticmethod
    def update_ticket_status(db: Session, ticket_id: int, status_data: TicketStatusUpdate) -> Ticket:
        """Update ticket status with validation"""
        try:
            ticket = TicketService.get_ticket(db, ticket_id)
            current_status = ticket.status
            new_status = status_data.status
            
            # Check if transition is valid
            if new_status not in TicketService.VALID_TRANSITIONS.get(current_status, []):
                logger.warning(f"Invalid status transition: {current_status} -> {new_status}")
                raise InvalidStatusTransitionError(current_status, new_status)
            
            ticket.status = new_status
            ticket.updated_at = datetime.utcnow()
            
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            logger.info(f"Ticket status updated: ID={ticket_id}, {current_status} -> {new_status}")
            return ticket
        except Exception as e:
            db.rollback()
            if isinstance(e, (TicketNotFoundError, InvalidStatusTransitionError)):
                raise
            logger.error(f"Error updating ticket status {ticket_id}: {str(e)}")
            raise
    
    @staticmethod
    def delete_ticket(db: Session, ticket_id: int) -> dict:
        """Delete a ticket (soft delete by setting status to Closed)"""
        try:
            ticket = TicketService.get_ticket(db, ticket_id)
            ticket.status = "Closed"
            ticket.updated_at = datetime.utcnow()
            
            db.add(ticket)
            db.commit()
            logger.info(f"Ticket deleted (closed): ID={ticket_id}")
            return {"message": f"Ticket {ticket_id} closed successfully"}
        except Exception as e:
            db.rollback()
            if isinstance(e, TicketNotFoundError):
                raise
            logger.error(f"Error deleting ticket {ticket_id}: {str(e)}")
            raise
