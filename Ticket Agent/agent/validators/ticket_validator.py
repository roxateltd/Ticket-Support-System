"""
Ticket data validation module.

Provides comprehensive validation for ticket data fields including
title, description, priority levels, and ticket-specific business rules.

Features:
- Field length validation
- Content validation (no injection, spam)
- Priority level validation
- Business rule enforcement
- Suggestion generation for corrections
"""

import re
from typing import Optional, Tuple, List
from enum import Enum
from dataclasses import dataclass
from agent.utils import ValidationError


class PriorityLevel(Enum):
    """Valid priority levels for tickets."""
    
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class FieldValidationResult:
    """Result of field validation."""
    
    is_valid: bool
    original_value: str
    cleaned_value: Optional[str] = None
    error_message: Optional[str] = None
    warnings: List[str] = None
    suggestions: List[str] = None
    
    def __post_init__(self):
        """Initialize mutable defaults."""
        if self.warnings is None:
            self.warnings = []
        if self.suggestions is None:
            self.suggestions = []


class TicketValidator:
    """
    Professional ticket data validator with business rule enforcement.
    
    Validates all ticket fields with comprehensive checks for content,
    length, format, and injection attacks.
    """
    
    # Field length constants
    MIN_TITLE_LENGTH = 5
    MAX_TITLE_LENGTH = 200
    MIN_DESCRIPTION_LENGTH = 10
    MAX_DESCRIPTION_LENGTH = 5000
    
    # Suspicious patterns (potential injection/spam)
    INJECTION_PATTERNS = {
        "sql": re.compile(r"(?i)(union|select|insert|update|delete|drop|exec|execute|script)", re.IGNORECASE),
        "html": re.compile(r"(<script|javascript:|onerror=|onclick=)", re.IGNORECASE),
        "path_traversal": re.compile(r"(\.\./|\.\.\\)", re.IGNORECASE),
    }
    
    # Spam patterns
    SPAM_PATTERNS = {
        "excessive_urls": re.compile(r"https?://\S+", re.IGNORECASE),
        "excessive_caps": None,  # Check separately
        "excessive_punctuation": re.compile(r"[!?]{3,}"),
        "repeated_chars": re.compile(r"(.)\1{4,}"),
    }
    
    def __init__(self):
        """Initialize the ticket validator."""
        pass
    
    def validate_ticket_title(self, title: str) -> FieldValidationResult:
        """
        Validate ticket title.
        
        Rules:
        - 5-200 characters
        - No leading/trailing whitespace
        - No injection patterns
        - No excessive special characters
        - No all caps (anti-spam)
        
        Args:
            title: Ticket title to validate
            
        Returns:
            FieldValidationResult with validation details
        """
        if not title or not isinstance(title, str):
            return FieldValidationResult(
                is_valid=False,
                original_value=str(title),
                error_message="Title must be a non-empty string"
            )
        
        # Clean whitespace
        cleaned = title.strip()
        
        # Check length
        if len(cleaned) < self.MIN_TITLE_LENGTH:
            return FieldValidationResult(
                is_valid=False,
                original_value=title,
                cleaned_value=cleaned,
                error_message=f"Title must be at least {self.MIN_TITLE_LENGTH} characters"
            )
        
        if len(cleaned) > self.MAX_TITLE_LENGTH:
            return FieldValidationResult(
                is_valid=False,
                original_value=title,
                cleaned_value=cleaned,
                error_message=f"Title must not exceed {self.MAX_TITLE_LENGTH} characters"
            )
        
        # Check for injection patterns
        for pattern_name, pattern in self.INJECTION_PATTERNS.items():
            if pattern.search(cleaned):
                return FieldValidationResult(
                    is_valid=False,
                    original_value=title,
                    cleaned_value=cleaned,
                    error_message=f"Title contains suspicious {pattern_name} pattern"
                )
        
        # Check for spam patterns
        warnings = []
        suggestions = []
        
        # Excessive URLs
        urls = re.findall(self.SPAM_PATTERNS["excessive_urls"], cleaned)
        if len(urls) > 1:
            warnings.append("Title contains multiple URLs (unusual)")
            suggestions.append("Avoid posting multiple links in title")
        
        # All caps
        if len(cleaned) > 10 and cleaned.isupper():
            warnings.append("Title is in all caps (spam indicator)")
            suggestions.append("Use normal capitalization for better readability")
        
        # Excessive punctuation
        if self.SPAM_PATTERNS["excessive_punctuation"].search(cleaned):
            warnings.append("Title contains excessive punctuation")
            suggestions.append("Use normal punctuation (1-2 marks)")
        
        # Repeated characters
        if self.SPAM_PATTERNS["repeated_chars"].search(cleaned):
            warnings.append("Title contains repeated characters")
            suggestions.append("Fix repeated characters (e.g., 'hellooooo' → 'hello')")
        
        return FieldValidationResult(
            is_valid=True,
            original_value=title,
            cleaned_value=cleaned,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def validate_ticket_description(self, description: str) -> FieldValidationResult:
        """
        Validate ticket description.
        
        Rules:
        - 10-5000 characters
        - No leading/trailing whitespace
        - No injection patterns
        - No excessive URLs/spam patterns
        - Reasonable word/line structure
        
        Args:
            description: Ticket description to validate
            
        Returns:
            FieldValidationResult with validation details
        """
        if not description or not isinstance(description, str):
            return FieldValidationResult(
                is_valid=False,
                original_value=str(description),
                error_message="Description must be a non-empty string"
            )
        
        # Clean whitespace
        cleaned = description.strip()
        
        # Check length
        if len(cleaned) < self.MIN_DESCRIPTION_LENGTH:
            return FieldValidationResult(
                is_valid=False,
                original_value=description,
                cleaned_value=cleaned,
                error_message=f"Description must be at least {self.MIN_DESCRIPTION_LENGTH} characters"
            )
        
        if len(cleaned) > self.MAX_DESCRIPTION_LENGTH:
            return FieldValidationResult(
                is_valid=False,
                original_value=description,
                cleaned_value=cleaned,
                error_message=f"Description must not exceed {self.MAX_DESCRIPTION_LENGTH} characters"
            )
        
        # Check for injection patterns
        for pattern_name, pattern in self.INJECTION_PATTERNS.items():
            if pattern.search(cleaned):
                return FieldValidationResult(
                    is_valid=False,
                    original_value=description,
                    cleaned_value=cleaned,
                    error_message=f"Description contains suspicious {pattern_name} pattern"
                )
        
        # Check for spam patterns
        warnings = []
        suggestions = []
        
        # Count URLs
        urls = re.findall(self.SPAM_PATTERNS["excessive_urls"], cleaned)
        if len(urls) > 3:
            warnings.append(f"Description contains {len(urls)} URLs (unusual)")
            suggestions.append("Limit URLs to 1-2 per description")
        
        # Check word count vs length (sanity check)
        word_count = len(cleaned.split())
        avg_word_length = len(cleaned) / max(word_count, 1)
        
        if avg_word_length < 3 or avg_word_length > 50:
            warnings.append("Description has unusual word structure")
            suggestions.append("Ensure description is actual content (not gibberish)")
        
        # Excessive punctuation
        punct_ratio = sum(1 for c in cleaned if c in "!?;:") / len(cleaned)
        if punct_ratio > 0.1:
            warnings.append("Description contains excessive punctuation")
            suggestions.append("Use normal punctuation throughout")
        
        # All caps check
        caps_ratio = sum(1 for c in cleaned if c.isupper()) / len(cleaned)
        if caps_ratio > 0.5:
            warnings.append("Description is mostly in caps")
            suggestions.append("Use normal capitalization for better readability")
        
        return FieldValidationResult(
            is_valid=True,
            original_value=description,
            cleaned_value=cleaned,
            warnings=warnings,
            suggestions=suggestions
        )
    
    def validate_priority(self, priority: str) -> FieldValidationResult:
        """
        Validate priority level.
        
        Args:
            priority: Priority level (low, medium, high, critical)
            
        Returns:
            FieldValidationResult with validation details
        """
        if not priority or not isinstance(priority, str):
            return FieldValidationResult(
                is_valid=False,
                original_value=str(priority),
                error_message="Priority must be a non-empty string"
            )
        
        # Normalize
        normalized = priority.lower().strip()
        
        # Check valid values
        valid_priorities = {p.value for p in PriorityLevel}
        
        if normalized not in valid_priorities:
            return FieldValidationResult(
                is_valid=False,
                original_value=priority,
                cleaned_value=normalized,
                error_message=f"Priority must be one of: {', '.join(sorted(valid_priorities))}"
            )
        
        return FieldValidationResult(
            is_valid=True,
            original_value=priority,
            cleaned_value=normalized
        )
    
    def validate_ticket_number(self, ticket_number: str) -> FieldValidationResult:
        """
        Validate ticket number format.
        
        Format: TKT-XXXXXXXXXX (alphanumeric, 3-20 chars total)
        
        Args:
            ticket_number: Ticket number to validate
            
        Returns:
            FieldValidationResult with validation details
        """
        if not ticket_number or not isinstance(ticket_number, str):
            return FieldValidationResult(
                is_valid=False,
                original_value=str(ticket_number),
                error_message="Ticket number must be a non-empty string"
            )
        
        # Normalize
        normalized = ticket_number.upper().strip()
        
        # Check format
        if not re.match(r"^[A-Z0-9\-]{3,20}$", normalized):
            return FieldValidationResult(
                is_valid=False,
                original_value=ticket_number,
                cleaned_value=normalized,
                error_message="Ticket number must be 3-20 alphanumeric characters with optional hyphens"
            )
        
        return FieldValidationResult(
            is_valid=True,
            original_value=ticket_number,
            cleaned_value=normalized
        )
    
    def validate_company_id(self, company_id: str) -> FieldValidationResult:
        """
        Validate company ID.
        
        Args:
            company_id: Company ID to validate
            
        Returns:
            FieldValidationResult with validation details
        """
        if not company_id or not isinstance(company_id, str):
            return FieldValidationResult(
                is_valid=False,
                original_value=str(company_id),
                error_message="Company ID must be a non-empty string"
            )
        
        # Normalize
        normalized = company_id.strip()
        
        # Check if it's a valid UUID or number
        if not re.match(r"^[a-zA-Z0-9\-]{1,50}$", normalized):
            return FieldValidationResult(
                is_valid=False,
                original_value=company_id,
                cleaned_value=normalized,
                error_message="Company ID contains invalid characters"
            )
        
        return FieldValidationResult(
            is_valid=True,
            original_value=company_id,
            cleaned_value=normalized
        )


def validate_ticket_title(title: str) -> Tuple[bool, str]:
    """
    Validate ticket title.
    
    Args:
        title: Ticket title to validate
        
    Returns:
        Tuple of (is_valid, error_message_or_cleaned_title)
    """
    validator = TicketValidator()
    result = validator.validate_ticket_title(title)
    
    if result.is_valid:
        return True, result.cleaned_value or ""
    else:
        return False, result.error_message or "Invalid title"


def validate_ticket_description(description: str) -> Tuple[bool, str]:
    """
    Validate ticket description.
    
    Args:
        description: Ticket description to validate
        
    Returns:
        Tuple of (is_valid, error_message_or_cleaned_description)
    """
    validator = TicketValidator()
    result = validator.validate_ticket_description(description)
    
    if result.is_valid:
        return True, result.cleaned_value or ""
    else:
        return False, result.error_message or "Invalid description"


def validate_priority_level(priority: str) -> Tuple[bool, str]:
    """
    Validate priority level.
    
    Args:
        priority: Priority level to validate
        
    Returns:
        Tuple of (is_valid, error_message_or_normalized_priority)
    """
    validator = TicketValidator()
    result = validator.validate_priority(priority)
    
    if result.is_valid:
        return True, result.cleaned_value or ""
    else:
        return False, result.error_message or "Invalid priority"
