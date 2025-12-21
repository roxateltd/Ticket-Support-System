"""
Phone number validation module.

Provides comprehensive phone number validation supporting international formats,
including US, Canada, UK, Australia, India, and other regions.

Features:
- Validation of international phone numbers
- Format normalization (E.164, national, international)
- Country-specific validation rules
- NANP compliance for North America
- PII masking for safe logging
"""

import re
from enum import Enum
from typing import Optional, Dict, Tuple
from dataclasses import dataclass
from agent.utils import ValidationError


class PhoneFormat(Enum):
    """Supported phone number formats."""
    
    E164 = "e164"  # +1234567890
    NATIONAL = "national"  # (123) 456-7890 or +1 123 456 7890
    INTERNATIONAL = "international"  # +1 123 456 7890
    PLAIN = "plain"  # 1234567890


class CountryPhoneInfo:
    """Phone number information for specific countries."""
    
    COUNTRY_CODES = {
        "US": {"code": 1, "length": 10, "pattern": r"^\d{10}$"},
        "CA": {"code": 1, "length": 10, "pattern": r"^\d{10}$"},
        "UK": {"code": 44, "length": 10, "pattern": r"^[0-9]{10}$"},
        "AU": {"code": 61, "length": 9, "pattern": r"^[0-9]{9}$"},
        "IN": {"code": 91, "length": 10, "pattern": r"^[6-9][0-9]{9}$"},
        "DE": {"code": 49, "length": 11, "pattern": r"^[0-9]{11}$"},
        "FR": {"code": 33, "length": 9, "pattern": r"^[0-9]{9}$"},
        "JP": {"code": 81, "length": 10, "pattern": r"^[0-9]{10}$"},
    }


@dataclass
class ValidatedPhone:
    """Result of phone number validation."""
    
    is_valid: bool
    original: str
    e164_format: Optional[str] = None
    national_format: Optional[str] = None
    country_code: Optional[str] = None
    national_number: Optional[str] = None
    error_message: Optional[str] = None
    
    def __str__(self) -> str:
        """Return E.164 format by default."""
        return self.e164_format or self.original


class PhoneValidator:
    """
    Professional phone number validator supporting international formats.
    
    Validates and normalizes phone numbers from various countries and formats.
    """
    
    # Regex patterns for different formats
    E164_PATTERN = re.compile(r"^\+[1-9]\d{1,14}$")
    US_PATTERN = re.compile(r"^(\+1)?[-.\s]?(\(?\d{3}\)?)?[-.\s]?\d{3}[-.\s]?\d{4}$")
    INTERNATIONAL_PATTERN = re.compile(r"^\+[1-9]\d{1,14}$")
    NANP_PATTERN = re.compile(r"^(\+1)?[-.\s]?(\(?\d{3}\)?)?[-.\s]?\d{3}[-.\s]?\d{4}$")
    
    def __init__(self):
        """Initialize the phone validator."""
        self.country_info = CountryPhoneInfo()
    
    def validate(self, phone_number: str, country: Optional[str] = None) -> ValidatedPhone:
        """
        Validate a phone number.
        
        Args:
            phone_number: Phone number to validate
            country: Optional country code (US, CA, UK, AU, IN, etc.)
            
        Returns:
            ValidatedPhone object with validation results
        """
        if not phone_number or not isinstance(phone_number, str):
            return ValidatedPhone(
                is_valid=False,
                original=str(phone_number),
                error_message="Phone number must be a non-empty string"
            )
        
        # Clean the input
        cleaned = self._clean_phone(phone_number)
        
        if not cleaned:
            return ValidatedPhone(
                is_valid=False,
                original=phone_number,
                error_message="Phone number contains no digits"
            )
        
        # Try country-specific validation if provided
        if country and country.upper() in self.country_info.COUNTRY_CODES:
            return self._validate_by_country(cleaned, country.upper(), phone_number)
        
        # Try E.164 format
        if self.E164_PATTERN.match(cleaned):
            return self._validate_e164(cleaned, phone_number)
        
        # Try US/NANP format (default)
        if self.US_PATTERN.match(phone_number):
            return self._validate_us_nanp(phone_number, cleaned)
        
        # Default validation: just check if we have enough digits
        digits = re.sub(r"\D", "", cleaned)
        if 10 <= len(digits) <= 15:
            return ValidatedPhone(
                is_valid=True,
                original=phone_number,
                e164_format=f"+{digits}",
                national_number=digits,
                error_message=None
            )
        
        return ValidatedPhone(
            is_valid=False,
            original=phone_number,
            error_message=f"Phone number has invalid length: {len(digits)} digits"
        )
    
    def _validate_e164(self, e164: str, original: str) -> ValidatedPhone:
        """Validate E.164 format phone number."""
        digits = e164[1:]  # Remove +
        country_code = None
        national_number = None
        
        # Try to identify country by code
        for country, info in self.country_info.COUNTRY_CODES.items():
            if digits.startswith(str(info["code"])):
                country_code = country
                national_number = digits[len(str(info["code"])):]
                break
        
        # If no country match found, default behavior
        if not country_code:
            national_number = digits[1:]  # Assume 1 digit country code
        
        return ValidatedPhone(
            is_valid=True,
            original=original,
            e164_format=e164,
            national_number=national_number,
            country_code=country_code,
            error_message=None
        )
    
    def _validate_us_nanp(self, original: str, cleaned: str) -> ValidatedPhone:
        """Validate US/NANP format phone number."""
        # Extract digits only
        digits = re.sub(r"\D", "", original)
        
        # Handle with or without country code
        if digits.startswith("1"):
            if len(digits) == 11:
                digits = digits[1:]  # Remove country code
            elif len(digits) != 10:
                return ValidatedPhone(
                    is_valid=False,
                    original=original,
                    error_message="US phone number must be 10 or 11 digits"
                )
        elif len(digits) != 10:
            return ValidatedPhone(
                is_valid=False,
                original=original,
                error_message="US phone number must be 10 digits (without country code)"
            )
        
        # Validate area code (not starting with 0 or 1, not 555 typically)
        area_code = digits[:3]
        if area_code[0] in "01":
            return ValidatedPhone(
                is_valid=False,
                original=original,
                error_message=f"Invalid US area code: {area_code}"
            )
        
        # Format as E.164
        e164 = f"+1{digits}"
        national = f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        
        return ValidatedPhone(
            is_valid=True,
            original=original,
            e164_format=e164,
            national_format=national,
            country_code="US",
            national_number=digits,
            error_message=None
        )
    
    def _validate_by_country(self, cleaned: str, country: str, original: str) -> ValidatedPhone:
        """Validate phone number for specific country."""
        info = self.country_info.COUNTRY_CODES.get(country)
        if not info:
            return ValidatedPhone(
                is_valid=False,
                original=original,
                error_message=f"Unsupported country code: {country}"
            )
        
        # Extract digits
        digits = re.sub(r"\D", "", original)
        
        # Handle country code prefix
        country_prefix = str(info["code"])
        if digits.startswith(country_prefix):
            digits = digits[len(country_prefix):]
        
        # Validate against country pattern
        if not re.match(info["pattern"], digits):
            return ValidatedPhone(
                is_valid=False,
                original=original,
                error_message=f"Invalid {country} phone number format"
            )
        
        # Format as E.164
        e164 = f"+{country_prefix}{digits}"
        
        return ValidatedPhone(
            is_valid=True,
            original=original,
            e164_format=e164,
            national_number=digits,
            country_code=country,
            error_message=None
        )
    
    def _clean_phone(self, phone: str) -> str:
        """
        Clean phone number for validation.
        
        Removes common separators while preserving digits and country code prefix.
        """
        # Remove common separators but keep +
        cleaned = re.sub(r"[\s\-\(\)\.x]", "", phone)
        return cleaned
    
    def format_phone(self, phone_number: str, format_type: PhoneFormat = PhoneFormat.E164,
                     country: Optional[str] = None) -> str:
        """
        Format a validated phone number.
        
        Args:
            phone_number: Phone number to format
            format_type: Desired format (E164, NATIONAL, INTERNATIONAL, PLAIN)
            country: Optional country code for formatting
            
        Returns:
            Formatted phone number or original if invalid
        """
        validated = self.validate(phone_number, country)
        
        if not validated.is_valid:
            return phone_number
        
        if format_type == PhoneFormat.E164:
            return validated.e164_format or phone_number
        elif format_type == PhoneFormat.NATIONAL:
            return validated.national_format or validated.e164_format or phone_number
        elif format_type == PhoneFormat.INTERNATIONAL:
            return validated.e164_format or phone_number
        elif format_type == PhoneFormat.PLAIN:
            return validated.national_number or phone_number
        
        return phone_number
    
    def mask_phone(self, phone_number: str) -> str:
        """
        Mask phone number for safe logging.
        
        Args:
            phone_number: Phone number to mask
            
        Returns:
            Masked phone number (e.g., +1 (***) ***-7890)
        """
        validated = self.validate(phone_number)
        
        if not validated.is_valid or not validated.e164_format:
            return "***-INVALID"
        
        # Extract digits
        digits = re.sub(r"\D", "", validated.e164_format)
        
        # Show only last 4 digits
        if len(digits) > 4:
            return f"***-***-{digits[-4:]}"
        
        return "***-INVALID"


def validate_phone(phone_number: str, country: Optional[str] = None) -> Tuple[bool, str]:
    """
    Validate a phone number.
    
    Args:
        phone_number: Phone number to validate
        country: Optional country code (US, CA, UK, etc.)
        
    Returns:
        Tuple of (is_valid, error_message_or_formatted_number)
    """
    validator = PhoneValidator()
    result = validator.validate(phone_number, country)
    
    if result.is_valid:
        return True, result.e164_format or ""
    else:
        return False, result.error_message or "Invalid phone number"
