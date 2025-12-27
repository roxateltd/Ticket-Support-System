"""
Database module for HR Ticket Agent

Handles saving tickets to the backend via API
"""

import logging
from typing import Dict, Any, Optional
from agent.ticket_api_client import TicketAPIClient
from agent.models import TicketData, PriorityLevel
from config.settings import get_settings

logger = logging.getLogger(__name__)


class TicketDatabase:
    """Database interface for ticket operations"""
    
    def __init__(self):
        self.settings = get_settings()
        self.api_client = TicketAPIClient(self.settings)
    
    def save_ticket(
        self,
        job_number: str,
        password: str,
        department: str,
        title: str,
        description: str,
        priority: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Save a ticket to the backend database.
        
        Args:
            job_number: Employee job number
            password: Employee password
            department: Department name
            title: Ticket title
            description: Ticket description
            priority: Priority level (low, medium, high, urgent)
        
        Returns:
            Ticket response data if successful, None if failed
        """
        try:
            # Normalize priority to lowercase
            priority_normalized = priority.lower().strip()
            
            # Map priority values to backend schema: low, medium, high, urgent
            priority_map = {
                "low": "low",
                "medium": "medium",
                "high": "high",
                "urgent": "urgent",
                "critical": "urgent",  # Map critical to urgent
            }
            
            # Use mapped priority or raise error if invalid
            if priority_normalized not in priority_map:
                logger.warning(f"Invalid priority '{priority}', defaulting to 'medium'")
                api_priority = "medium"
            else:
                api_priority = priority_map[priority_normalized]
            
            logger.debug(f"Creating ticket with job_number={job_number}, department={department}, priority={api_priority}")
            
            # Prepare payload for backend API - ALL FIELDS REQUIRED
            # Priority must be one of: low, medium, high, urgent
            payload = {
                "title": title,
                "description": description,
                "priority": api_priority,  # Use backend schema value
                "job_number": job_number,  # REQUIRED
                "name": f"Employee {job_number}",  # REQUIRED
                "department": department,  # REQUIRED
            }
            
            logger.debug(f"Creating ticket with payload: {payload}")
            
            # Send to backend API
            logger.info(f"Saving ticket: {title} with priority {api_priority} for employee {job_number}")
            result = self.api_client.create_ticket_direct(payload)
            
            if result:
                ticket_id = result.get("id") or result.get("ticket_id") or result.get("reference_number", "unknown")
                logger.info(f"Ticket created successfully: {ticket_id}")
                return result
            else:
                logger.error("Failed to create ticket: API returned no result")
                return None
                
        except Exception as e:
            logger.error(f"Error saving ticket: {str(e)}", exc_info=True)
            raise


# Singleton instance
_ticket_db: Optional[TicketDatabase] = None


def get_ticket_database() -> TicketDatabase:
    """Get or create ticket database instance"""
    global _ticket_db
    if _ticket_db is None:
        _ticket_db = TicketDatabase()
    return _ticket_db
