import streamlit as st
from datetime import datetime, date
from typing import Any, Optional, Union
import re

def format_datetime(dt: Any) -> str:
    """
    Format datetime object or string to readable format
    
    Args:
        dt: datetime object, date object, or ISO string
        
    Returns:
        Formatted date string
    """
    if dt is None:
        return "N/A"
    
    try:
        if isinstance(dt, str):
            # Try to parse ISO format
            dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
        elif isinstance(dt, date) and not isinstance(dt, datetime):
            # Convert date to datetime
            dt = datetime.combine(dt, datetime.min.time())
        
        if isinstance(dt, datetime):
            return dt.strftime("%d/%m/%Y %I:%M %p")
        
        return str(dt)
    except (ValueError, AttributeError):
        return str(dt) if dt else "N/A"

def format_currency(amount: Union[float, int, str], currency: str = "AUD") -> str:
    """
    Format currency amount for Australian dollars
    
    Args:
        amount: Numeric amount
        currency: Currency code (default AUD)
        
    Returns:
        Formatted currency string
    """
    try:
        if isinstance(amount, str):
            # Extract numeric value from string
            numeric_match = re.search(r'[\d,]+\.?\d*', amount.replace('$', '').replace(',', ''))
            if numeric_match:
                amount = float(numeric_match.group().replace(',', ''))
            else:
                return amount
        
        if currency.upper() == "AUD":
            return f"${amount:,.2f} AUD"
        else:
            return f"{amount:,.2f} {currency}"
    except (ValueError, TypeError):
        return str(amount)

def get_status_color(status: str) -> str:
    """
    Get color indicator for application status
    
    Args:
        status: Application status string
        
    Returns:
        Colored status indicator
    """
    status_colors = {
        'pending review': '🟡',
        'pending': '🟡',
        'under assessment': '🔵',
        'requires more information': '🟠',
        'requires attention': '🟠',
        'approved': '🟢',
        'approved with conditions': '🟢',
        'rejected': '🔴',
        'withdrawn': '⚫'
    }
    
    return status_colors.get(status.lower(), '⚪')

def validate_email(email: str) -> bool:
    """
    Validate email address format
    
    Args:
        email: Email address string
        
    Returns:
        True if valid email format
    """
    if not email:
        return False
    
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(email_pattern, email) is not None

def validate_australian_phone(phone: str) -> bool:
    """
    Validate Australian phone number format
    
    Args:
        phone: Phone number string
        
    Returns:
        True if valid Australian phone format
    """
    if not phone:
        return False
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Australian phone number patterns
    # Mobile: 04xx xxx xxx (10 digits total)
    # Landline: 0x xxxx xxxx (10 digits total)
    # International format: +61 x xxxx xxxx
    
    if digits_only.startswith('61') and len(digits_only) == 11:
        # International format without +
        return True
    elif digits_only.startswith('0') and len(digits_only) == 10:
        # Domestic format
        return True
    elif len(digits_only) == 9:
        # Without leading 0 or country code
        return True
    
    return False

def validate_abn_format(abn: str) -> bool:
    """
    Validate Australian Business Number (ABN) format and checksum
    
    Args:
        abn: ABN string
        
    Returns:
        True if valid ABN format
    """
    if not abn:
        return False
    
    # Remove spaces and dashes
    abn_clean = re.sub(r'[^0-9]', '', abn)
    
    # Must be exactly 11 digits
    if len(abn_clean) != 11:
        return False
    
    # Validate checksum
    try:
        weights = [10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19]
        
        # Subtract 1 from first digit
        first_digit = int(abn_clean[0]) - 1
        if first_digit < 0:
            return False
        
        # Calculate weighted sum
        total = first_digit * weights[0]
        for i in range(1, 11):
            total += int(abn_clean[i]) * weights[i]
        
        # Check if divisible by 89
        return total % 89 == 0
    except (ValueError, IndexError):
        return False

def validate_bsb_format(bsb: str) -> bool:
    """
    Validate Bank State Branch (BSB) format
    
    Args:
        bsb: BSB string
        
    Returns:
        True if valid BSB format
    """
    if not bsb:
        return False
    
    # Remove spaces and dashes
    bsb_clean = re.sub(r'[^0-9]', '', bsb)
    
    # Must be exactly 6 digits
    return len(bsb_clean) == 6 and bsb_clean.isdigit()

def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    if not filename:
        return "unknown_file"
    
    # Remove or replace unsafe characters
    sanitized = re.sub(r'[^\w\-_\.]', '_', filename)
    
    # Limit length
    if len(sanitized) > 100:
        name, ext = splitext(sanitized)
        sanitized = name[:90] + ext
    
    return sanitized

def calculate_age(birth_date: Union[date, datetime, str]) -> Optional[int]:
    """
    Calculate age from birth date
    
    Args:
        birth_date: Birth date as date, datetime, or string
        
    Returns:
        Age in years or None if invalid
    """
    try:
        if isinstance(birth_date, str):
            # Try common date formats
            for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y']:
                try:
                    birth_date = datetime.strptime(birth_date, fmt).date()
                    break
                except ValueError:
                    continue
            else:
                return None
        elif isinstance(birth_date, datetime):
            birth_date = birth_date.date()
        
        if not isinstance(birth_date, date):
            return None
        
        today = date.today()
        age = today.year - birth_date.year
        
        # Adjust if birthday hasn't occurred this year
        if today < birth_date.replace(year=today.year):
            age -= 1
        
        return age
    except (ValueError, AttributeError):
        return None

def is_business_hours() -> bool:
    """
    Check if current time is within Australian business hours (9 AM - 5 PM AEST)
    
    Returns:
        True if within business hours
    """
    now = datetime.now()
    
    # Simple check for business hours (9 AM - 5 PM)
    # In a real application, you might want to handle timezones properly
    return 9 <= now.hour < 17 and now.weekday() < 5

def extract_dollar_amount(text: str) -> Optional[float]:
    """
    Extract dollar amount from text
    
    Args:
        text: Text containing dollar amount
        
    Returns:
        Extracted amount or None if not found
    """
    if not text:
        return None
    
    # Look for patterns like $123,456.78 or 123,456.78
    pattern = r'\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
    match = re.search(pattern, text.replace(' ', ''))
    
    if match:
        try:
            amount_str = match.group(1).replace(',', '')
            return float(amount_str)
        except ValueError:
            return None
    
    return None

def format_australian_phone(phone: str) -> str:
    """
    Format phone number to Australian standard
    
    Args:
        phone: Phone number string
        
    Returns:
        Formatted phone number
    """
    if not phone:
        return phone
    
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)
    
    # Format based on length and pattern
    if len(digits_only) == 10 and digits_only.startswith('0'):
        # Domestic format: 0x xxxx xxxx
        if digits_only.startswith('04'):
            # Mobile: 04xx xxx xxx
            return f"{digits_only[:4]} {digits_only[4:7]} {digits_only[7:]}"
        else:
            # Landline: 0x xxxx xxxx
            return f"{digits_only[:2]} {digits_only[2:6]} {digits_only[6:]}"
    elif len(digits_only) == 11 and digits_only.startswith('61'):
        # International format: +61 x xxxx xxxx
        return f"+61 {digits_only[2]} {digits_only[3:7]} {digits_only[7:]}"
    
    return phone  # Return original if can't format

def mask_sensitive_data(data: str, mask_char: str = '*', show_last: int = 4) -> str:
    """
    Mask sensitive data showing only last few characters
    
    Args:
        data: Sensitive data string
        mask_char: Character to use for masking
        show_last: Number of characters to show at end
        
    Returns:
        Masked string
    """
    if not data or len(data) <= show_last:
        return data
    
    mask_length = len(data) - show_last
    return mask_char * mask_length + data[-show_last:]

def create_download_link(data: bytes, filename: str, mime_type: str = "application/octet-stream") -> None:
    """
    Create a download button for binary data
    
    Args:
        data: Binary data to download
        filename: Suggested filename
        mime_type: MIME type of the data
    """
    st.download_button(
        label=f"📥 Download {filename}",
        data=data,
        file_name=filename,
        mime=mime_type
    )

def display_confidence_badge(confidence: float) -> str:
    """
    Display confidence score as colored badge
    
    Args:
        confidence: Confidence score (0.0 - 1.0)
        
    Returns:
        Colored confidence indicator
    """
    if confidence >= 0.9:
        return f"🟢 {confidence:.2f}"
    elif confidence >= 0.7:
        return f"🟡 {confidence:.2f}"
    elif confidence >= 0.5:
        return f"🟠 {confidence:.2f}"
    else:
        return f"🔴 {confidence:.2f}"

def pluralize(count: int, singular: str, plural: str = None) -> str:
    """
    Return singular or plural form based on count
    
    Args:
        count: Number to check
        singular: Singular form of word
        plural: Plural form (defaults to singular + 's')
        
    Returns:
        Appropriate form of the word
    """
    if plural is None:
        plural = singular + 's'
    
    return singular if count == 1 else plural

def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Text to truncate
        max_length: Maximum length before truncation
        suffix: Suffix to add when truncated
        
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix

from os import path

def splitext(filename: str) -> tuple:
    """Split filename into name and extension"""
    return path.splitext(filename)
