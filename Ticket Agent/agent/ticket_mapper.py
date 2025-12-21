"""
Ticket mapper module.

Converts voice input, raw data, and user input into validated ticket data
suitable for API submission. Handles normalization, field mapping, and
transformation of various input formats.

Features:
- Voice input normalization
- Field mapping and transformation
- Data type conversion
- Suggestion generation
- Conversation context extraction
"""

from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

from agent.models import (
    TicketData, CustomerInfo, TicketStatus, PriorityLevel
)
from agent.validators.phone_validator import PhoneValidator
from agent.validators.email_validator import EmailValidator
from agent.validators.ticket_validator import TicketValidator
from agent.utils import logger
from agent.utils import ValidationError


@dataclass
class MappingResult:
    """Result of ticket mapping operation."""
    
    success: bool
    ticket_data: Optional[TicketData] = None
    errors: List[str] = None
    warnings: List[str] = None
    missing_fields: List[str] = None
    
    def __post_init__(self):
        """Initialize mutable defaults."""
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []
        if self.missing_fields is None:
            self.missing_fields = []


class TicketMapper:
    """
    Maps raw input data to validated TicketData objects.
    
    Handles conversion from various input formats, normalization,
    and comprehensive validation.
    """
    
    def __init__(self):
        """Initialize the ticket mapper."""
        self.phone_validator = PhoneValidator()
        self.email_validator = EmailValidator()
        self.ticket_validator = TicketValidator()
    
    def map_from_dict(self, data: Dict[str, Any], 
                      company_id: str, department_id: str,
                      partial: bool = False) -> MappingResult:
        """
        Map dictionary data to TicketData.
        
        Args:
            data: Dictionary with ticket information
            company_id: Company ID for the ticket
            department_id: Department ID for the ticket
            partial: If True, allows missing fields (for conversation flows)
            
        Returns:
            MappingResult with mapped ticket or errors
        """
        errors = []
        warnings = []
        missing_fields = []
        
        try:
            # Extract and validate customer info
            customer_result = self._extract_customer_info(data)
            if not customer_result[0]:
                if not partial:
                    errors.append(f"Invalid customer info: {customer_result[1]}")
                    return MappingResult(
                        success=False,
                        errors=errors,
                        missing_fields=missing_fields
                    )
                warnings.append(f"Customer info issue: {customer_result[1]}")
            
            customer_info = customer_result[2] if len(customer_result) > 2 else None
            
            # Extract and validate title
            title = data.get("title") or data.get("subject") or ""
            title_result = self.ticket_validator.validate_ticket_title(title)
            
            if not title_result.is_valid:
                if not partial:
                    errors.append(f"Invalid title: {title_result.error_message}")
                    missing_fields.append("title")
                else:
                    warnings.append(f"Title issue: {title_result.error_message}")
                title = ""
            else:
                title = title_result.cleaned_value
                if title_result.suggestions:
                    warnings.extend(title_result.suggestions)
            
            # Extract and validate description
            description = data.get("description") or data.get("issue") or data.get("problem") or ""
            desc_result = self.ticket_validator.validate_ticket_description(description)
            
            if not desc_result.is_valid:
                if not partial:
                    errors.append(f"Invalid description: {desc_result.error_message}")
                    missing_fields.append("description")
                else:
                    warnings.append(f"Description issue: {desc_result.error_message}")
                description = ""
            else:
                description = desc_result.cleaned_value
                if desc_result.suggestions:
                    warnings.extend(desc_result.suggestions)
            
            # Extract and validate priority
            priority = data.get("priority", "medium").lower()
            priority_result = self.ticket_validator.validate_priority(priority)
            
            if not priority_result.is_valid:
                warnings.append(f"Invalid priority: {priority_result.error_message}, using 'medium'")
                priority = PriorityLevel.MEDIUM
            else:
                priority = PriorityLevel(priority_result.cleaned_value)
            
            # Check for required fields
            if not title and not partial:
                missing_fields.append("title")
            if not description and not partial:
                missing_fields.append("description")
            if not customer_info and not partial:
                missing_fields.append("customer_info")
            
            if missing_fields and not partial:
                return MappingResult(
                    success=False,
                    errors=[f"Missing required fields: {', '.join(missing_fields)}"],
                    missing_fields=missing_fields
                )
            
            # Build ticket data
            ticket_data = TicketData(
                title=title,
                description=description,
                priority=priority,
                customer_info=customer_info,
                company_id=company_id,
                department_id=department_id,
                status=TicketStatus.OPEN,
                tags=data.get("tags", []),
                created_at=datetime.utcnow(),
                metadata=data.get("metadata", {})
            )
            
            return MappingResult(
                success=True,
                ticket_data=ticket_data,
                warnings=warnings
            )
        
        except Exception as e:
            logger.error(f"Error mapping ticket data: {str(e)}")
            errors.append(f"Mapping error: {str(e)}")
            return MappingResult(success=False, errors=errors)
    
    def map_from_voice_transcript(self, transcript: str,
                                  company_id: str, department_id: str,
                                  context: Optional[Dict[str, Any]] = None) -> MappingResult:
        """
        Map voice transcript to TicketData.
        
        Extracts ticket information from natural language transcript,
        combining with any conversation context.
        
        Args:
            transcript: Voice transcript text
            company_id: Company ID
            department_id: Department ID
            context: Optional conversation context with extracted info
            
        Returns:
            MappingResult with mapped ticket
        """
        context = context or {}
        data = {}
        
        # Use context first, then extract from transcript
        if "title" in context:
            data["title"] = context["title"]
        if "description" in context:
            data["description"] = context["description"]
        if "priority" in context:
            data["priority"] = context["priority"]
        if "customer_info" in context:
            data.update({"customer_info": context["customer_info"]})
        
        # Extract additional info from transcript if not in context
        if not data.get("title"):
            data["title"] = self._extract_subject_from_transcript(transcript)
        
        if not data.get("description"):
            data["description"] = transcript
        
        return self.map_from_dict(data, company_id, department_id, partial=True)
    
    def enrich_from_context(self, ticket_data: TicketData,
                           context: Dict[str, Any]) -> TicketData:
        """
        Enrich ticket data with additional context information.
        
        Args:
            ticket_data: Base ticket data
            context: Additional context information
            
        Returns:
            Enriched TicketData
        """
        # Add tags from context
        if "tags" in context:
            ticket_data.tags.extend(context["tags"])
        
        # Add metadata from context
        if "metadata" in context:
            ticket_data.metadata.update(context["metadata"])
        
        # Add attachments
        if "attachments" in context:
            if not hasattr(ticket_data, "attachments"):
                ticket_data.attachments = []
            ticket_data.attachments.extend(context["attachments"])
        
        return ticket_data
    
    def _extract_customer_info(self, data: Dict[str, Any]) -> Tuple[bool, str, Optional[CustomerInfo]]:
        """
        Extract and validate customer information from data.
        
        Returns:
            Tuple of (is_valid, error_message, customer_info)
        """
        try:
            # Check if already have CustomerInfo object
            if "customer_info" in data and isinstance(data["customer_info"], CustomerInfo):
                return True, "", data["customer_info"]
            
            # Extract fields
            name = data.get("customer_name") or data.get("name") or ""
            email = data.get("email") or ""
            phone = data.get("phone") or ""
            
            if not name:
                return False, "Customer name is required", None
            
            # Validate email if provided
            if email:
                email_valid, normalized_email = self.email_validator.validate(email)
                if not email_valid:
                    return False, f"Invalid email: {normalized_email}", None
                email = normalized_email
            
            # Validate phone if provided
            if phone:
                phone_valid = self.phone_validator.validate(phone)
                if not phone_valid.is_valid:
                    return False, f"Invalid phone: {phone_valid.error_message}", None
                phone = phone_valid.e164_format or ""
            
            customer_info = CustomerInfo(
                name=name,
                email=email or None,
                phone=phone or None
            )
            
            return True, "", customer_info
        
        except Exception as e:
            return False, str(e), None
    
    def _extract_subject_from_transcript(self, transcript: str) -> str:
        """
        Extract a subject/title from voice transcript.
        
        Uses heuristics to find the first sentence or main clause.
        
        Args:
            transcript: Voice transcript
            
        Returns:
            Extracted subject or first 50 chars of transcript
        """
        if not transcript:
            return ""
        
        # Try to get first sentence
        sentences = transcript.split(".")
        if sentences:
            first_sentence = sentences[0].strip()
            if len(first_sentence) > 5:
                # Capitalize properly
                first_sentence = first_sentence[0].upper() + first_sentence[1:] if len(first_sentence) > 1 else first_sentence.upper()
                return first_sentence[:200]  # Max title length
        
        # Fallback to first N characters
        return transcript[:200].strip()


def map_ticket_data(data: Dict[str, Any], company_id: str,
                   department_id: str, partial: bool = False) -> MappingResult:
    """
    Map dictionary data to TicketData.
    
    Args:
        data: Dictionary with ticket information
        company_id: Company ID
        department_id: Department ID
        partial: Allow missing fields
        
    Returns:
        MappingResult with ticket data or errors
    """
    mapper = TicketMapper()
    return mapper.map_from_dict(data, company_id, department_id, partial)


def map_from_voice(transcript: str, company_id: str,
                  department_id: str, context: Optional[Dict[str, Any]] = None) -> MappingResult:
    """
    Map voice transcript to TicketData.
    
    Args:
        transcript: Voice transcript
        company_id: Company ID
        department_id: Department ID
        context: Optional conversation context
        
    Returns:
        MappingResult with ticket data
    """
    mapper = TicketMapper()
    return mapper.map_from_voice_transcript(transcript, company_id, department_id, context)
