"""
Input validation for the Fake News Detection System.
Validates text input and URLs before processing.
"""

import re
from urllib.parse import urlparse
from config.settings import ValidationConfig


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


def validate_text_input(text: str) -> dict:
    """
    Validate raw text input.
    
    Rules:
    - Must not be empty
    - Must have at least MIN_WORD_COUNT words
    - Must have at least MIN_ALPHABETIC_RATIO alphabetic characters
    
    Args:
        text: The input text to validate
        
    Returns:
        dict with 'valid' (bool) and 'error' (str or None)
    """
    if not text or not text.strip():
        return {
            "valid": False,
            "error": "Input text cannot be empty."
        }
    
    text = text.strip()
    
    # Check word count
    words = text.split()
    if len(words) < ValidationConfig.MIN_WORD_COUNT:
        return {
            "valid": False,
            "error": f"Text must contain at least {ValidationConfig.MIN_WORD_COUNT} words. "
                     f"You provided {len(words)} words."
        }
    
    # Check alphabetic ratio
    total_chars = len(text.replace(" ", ""))
    if total_chars == 0:
        return {
            "valid": False,
            "error": "Text contains no valid characters."
        }
    
    alpha_chars = sum(1 for c in text if c.isalpha())
    alpha_ratio = alpha_chars / total_chars
    
    if alpha_ratio < ValidationConfig.MIN_ALPHABETIC_RATIO:
        return {
            "valid": False,
            "error": f"Text must be at least {int(ValidationConfig.MIN_ALPHABETIC_RATIO * 100)}% "
                     f"alphabetic characters. Your text is {int(alpha_ratio * 100)}% alphabetic."
        }
    
    return {
        "valid": True,
        "error": None
    }


def validate_url(url: str) -> dict:
    """
    Validate URL input.
    
    Rules:
    - Must not be empty
    - Must be a valid URL format
    - Must use http or https protocol
    
    Args:
        url: The URL to validate
        
    Returns:
        dict with 'valid' (bool), 'error' (str or None), and 'parsed_url'
    """
    if not url or not url.strip():
        return {
            "valid": False,
            "error": "URL cannot be empty.",
            "parsed_url": None
        }
    
    url = url.strip()
    
    # Add protocol if missing
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    
    try:
        parsed = urlparse(url)
        
        # Check for valid scheme
        if parsed.scheme not in ("http", "https"):
            return {
                "valid": False,
                "error": "URL must use http or https protocol.",
                "parsed_url": None
            }
        
        # Check for valid domain
        if not parsed.netloc:
            return {
                "valid": False,
                "error": "Invalid URL format. Please provide a valid domain.",
                "parsed_url": None
            }
        
        # Basic domain format check
        domain_pattern = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]*[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$'
        domain = parsed.netloc.split(':')[0]  # Remove port if present
        
        if not re.match(domain_pattern, domain) and domain != "localhost":
            return {
                "valid": False,
                "error": f"Invalid domain format: {domain}",
                "parsed_url": None
            }
        
        return {
            "valid": True,
            "error": None,
            "parsed_url": parsed,
            "normalized_url": url
        }
        
    except Exception as e:
        return {
            "valid": False,
            "error": f"URL parsing error: {str(e)}",
            "parsed_url": None
        }


def determine_input_type(text: str = None, url: str = None) -> str:
    """
    Determine whether the input is text or URL.
    
    Returns:
        "text", "url", or "none"
    """
    if url and url.strip():
        return "url"
    elif text and text.strip():
        return "text"
    return "none"
