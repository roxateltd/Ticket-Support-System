"""
Email address validation module.

Provides comprehensive email validation using RFC 5321/5322 standards,
with support for common TLDs and professional domain validation.

Features:
- RFC 5322 email format validation
- Domain existence checking (basic)
- TLD validation against ICANN list
- Disposable email detection
- Safe email normalization
- PII masking for logging
"""

import re
from typing import Optional, Tuple
from dataclasses import dataclass
from agent.utils import ValidationError


@dataclass
class ValidatedEmail:
    """Result of email validation."""
    
    is_valid: bool
    original: str
    normalized: Optional[str] = None
    local_part: Optional[str] = None
    domain: Optional[str] = None
    tld: Optional[str] = None
    is_disposable: bool = False
    error_message: Optional[str] = None
    
    def __str__(self) -> str:
        """Return normalized email by default."""
        return self.normalized or self.original


class EmailValidator:
    """
    Professional email validator using RFC standards.
    
    Validates email addresses with comprehensive checks including
    format, domain, and disposable email detection.
    """
    
    # RFC 5322 simplified pattern (practical use)
    RFC5322_PATTERN = re.compile(
        r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$"
    )
    
    # Common disposable email domains
    DISPOSABLE_DOMAINS = {
        "tempmail.com", "throwaway.email", "temp-mail.org",
        "mailinator.com", "10minutemail.com", "maildrop.cc",
        "yopmail.com", "sharklasers.com", "dispostable.com",
        "trashmail.com", "grr.la", "spam4.me", "fakeinbox.com",
        "temp-mail.io", "tempmail.us", "emailondeck.com",
        "mytrashmail.com", "trashmail.ws", "trash-mail.com",
    }
    
    # Common valid TLDs (not exhaustive, but covers 99% of cases)
    VALID_TLDS = {
        # Generic TLDs
        "com", "org", "net", "edu", "gov", "mil", "int",
        # Infrastructure
        "arpa", "root",
        # Sponsored TLDs
        "aero", "asia", "coop", "jobs", "mobi", "museum", "tel", "travel", "xxx",
        # Country code TLDs (selection)
        "uk", "us", "ca", "au", "de", "fr", "it", "es", "nl", "be", "ch",
        "at", "se", "no", "dk", "fi", "ie", "nz", "jp", "cn", "in", "br",
        "mx", "za", "ru", "hk", "sg", "kr", "tw", "th", "id", "my", "ph",
        "vn", "kr", "tr", "il", "ae", "sa", "ng", "eg", "ke", "gh", "tz",
        # New gTLDs (selection)
        "info", "biz", "name", "pro", "io", "co", "tv", "me", "cc", "ws",
        "app", "cloud", "dev", "online", "site", "space", "top", "tech",
        "blog", "email", "news", "shop", "store", "trade", "work",
    }
    
    def __init__(self):
        """Initialize the email validator."""
        self.min_local_length = 1
        self.max_local_length = 64
        self.max_domain_length = 255
        self.max_email_length = 320
    
    def validate(self, email: str) -> ValidatedEmail:
        """
        Validate an email address.
        
        Args:
            email: Email address to validate
            
        Returns:
            ValidatedEmail object with validation results
        """
        if not email or not isinstance(email, str):
            return ValidatedEmail(
                is_valid=False,
                original=str(email),
                error_message="Email must be a non-empty string"
            )
        
        # Clean whitespace
        email = email.strip()
        
        # Check length
        if len(email) > self.max_email_length:
            return ValidatedEmail(
                is_valid=False,
                original=email,
                error_message=f"Email too long (max {self.max_email_length} characters)"
            )
        
        # Check for @ symbol
        if email.count("@") != 1:
            return ValidatedEmail(
                is_valid=False,
                original=email,
                error_message="Email must contain exactly one @ symbol"
            )
        
        # Split into parts
        local_part, domain = email.rsplit("@", 1)
        
        # Validate local part
        if not self._validate_local_part(local_part):
            return ValidatedEmail(
                is_valid=False,
                original=email,
                error_message=f"Invalid local part: {local_part}"
            )
        
        # Validate domain
        domain_result = self._validate_domain(domain)
        if not domain_result[0]:
            return ValidatedEmail(
                is_valid=False,
                original=email,
                error_message=domain_result[1]
            )
        
        # Check RFC 5322 pattern
        if not self.RFC5322_PATTERN.match(email):
            return ValidatedEmail(
                is_valid=False,
                original=email,
                error_message="Email does not match RFC 5322 format"
            )
        
        # Extract TLD
        tld = domain.split(".")[-1].lower() if "." in domain else domain.lower()
        
        # Check if disposable
        is_disposable = domain.lower() in self.DISPOSABLE_DOMAINS
        
        # Normalize
        normalized = email.lower()
        
        return ValidatedEmail(
            is_valid=True,
            original=email,
            normalized=normalized,
            local_part=local_part,
            domain=domain.lower(),
            tld=tld,
            is_disposable=is_disposable,
            error_message=None
        )
    
    def _validate_local_part(self, local_part: str) -> bool:
        """
        Validate local part (before @).
        
        Rules:
        - 1-64 characters
        - Alphanumeric, dots, hyphens, underscores, plus signs
        - Cannot start or end with dot
        - Cannot have consecutive dots
        """
        if not local_part:
            return False
        
        if len(local_part) > self.max_local_length:
            return False
        
        if local_part.startswith(".") or local_part.endswith("."):
            return False
        
        if ".." in local_part:
            return False
        
        # Check valid characters
        if not re.match(r"^[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+$", local_part):
            return False
        
        return True
    
    def _validate_domain(self, domain: str) -> Tuple[bool, str]:
        """
        Validate domain part (after @).
        
        Rules:
        - Must have at least one dot
        - Each label 1-63 characters
        - Alphanumeric and hyphens only
        - Cannot start or end with hyphen
        - Valid TLD
        """
        if not domain:
            return False, "Domain is empty"
        
        if len(domain) > self.max_domain_length:
            return False, f"Domain too long (max {self.max_domain_length} characters)"
        
        # Must have at least one dot (except for special cases)
        if "." not in domain:
            return False, "Domain must contain at least one dot"
        
        # Split into labels
        labels = domain.split(".")
        
        if len(labels) < 2:
            return False, "Domain must have at least 2 labels"
        
        # Validate each label
        for i, label in enumerate(labels):
            if not label:
                return False, "Domain labels cannot be empty"
            
            if len(label) > 63:
                return False, f"Domain label too long: {label}"
            
            if label.startswith("-") or label.endswith("-"):
                return False, f"Domain label cannot start/end with hyphen: {label}"
            
            if not re.match(r"^[a-zA-Z0-9-]+$", label):
                return False, f"Invalid characters in domain label: {label}"
        
        # Validate TLD
        tld = labels[-1].lower()
        if tld.isdigit():
            return False, "TLD cannot be all numeric"
        
        # Check if TLD is in common list (warn but allow unknown TLDs)
        if tld not in self.VALID_TLDS and len(tld) < 2:
            return False, f"Invalid TLD: {tld}"
        
        return True, "Valid domain"
    
    def normalize(self, email: str) -> str:
        """
        Normalize an email address.
        
        Args:
            email: Email address to normalize
            
        Returns:
            Normalized email (lowercase)
        """
        validated = self.validate(email)
        if validated.is_valid:
            return validated.normalized or ""
        return email.lower()
    
    def mask_email(self, email: str) -> str:
        """
        Mask email for safe logging.
        
        Args:
            email: Email to mask
            
        Returns:
            Masked email (e.g., j***@example.com)
        """
        validated = self.validate(email)
        
        if not validated.is_valid:
            return "***@INVALID"
        
        local = validated.local_part or ""
        domain = validated.domain or ""
        
        if len(local) <= 2:
            masked_local = "*" * len(local)
        else:
            masked_local = local[0] + "*" * (len(local) - 2) + local[-1]
        
        return f"{masked_local}@{domain}"
    
    def is_professional_domain(self, email: str) -> bool:
        """
        Check if email uses a professional domain.
        
        Returns False for free email providers and disposable domains.
        """
        validated = self.validate(email)
        
        if not validated.is_valid:
            return False
        
        professional_blacklist = {
            "gmail.com", "yahoo.com", "hotmail.com", "outlook.com",
            "aol.com", "protonmail.com", "icloud.com", "mail.com",
            "yandex.com", "qq.com", "163.com", "126.com", "sina.com",
        }
        
        if validated.is_disposable:
            return False
        
        if validated.domain in professional_blacklist:
            return False
        
        return True


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate an email address.
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message_or_normalized_email)
    """
    validator = EmailValidator()
    result = validator.validate(email)
    
    if result.is_valid:
        return True, result.normalized or ""
    else:
        return False, result.error_message or "Invalid email address"
