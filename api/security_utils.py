# api/security_utils.py
import re
from django.core.exceptions import ValidationError

def validate_password_strength(password):
    """
    Validate password strength according to security standards
    """
    errors = []
    
    # Minimum length
    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")
    
    # Maximum length (prevent DoS attacks with extremely long passwords)
    if len(password) > 128:
        errors.append("Password must be less than 128 characters")
    
    # Check for uppercase letters
    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")
    
    # Check for lowercase letters
    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")
    
    # Check for numbers
    if not re.search(r'\d', password):
        errors.append("Password must contain at least one number")
    
    # Check for special characters
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")
    
    # Check for common patterns (optional)
    common_patterns = [
        r'12345678',
        r'password',
        r'qwerty',
        r'admin',
        r'letmein',
        r'welcome',
    ]
    
    password_lower = password.lower()
    for pattern in common_patterns:
        if pattern in password_lower:
            errors.append(f"Password contains a common pattern: {pattern}")
            break
    
    if errors:
        raise ValidationError(errors)
    
    return True