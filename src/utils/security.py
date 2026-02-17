"""Security utilities and input validation"""
import re
import hashlib
from typing import Any
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
from src.config.settings import settings
from src.utils.logger import log_security_event

api_key_header = APIKeyHeader(name=settings.API_KEY_HEADER, auto_error=False)


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    """Verify API key"""
    if not api_key:
        log_security_event("missing_api_key", {"ip": "unknown"})
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing API key"
        )
    
    # Hash the API key for comparison
    hashed_key = hashlib.sha256(api_key.encode()).hexdigest()
    
    # In production, compare against stored hashed keys
    # For now, we'll use a simple check
    if not api_key.startswith("sk-"):
        log_security_event("invalid_api_key", {"key_prefix": api_key[:5]})
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    return api_key


def sanitize_input(value: str, max_length: int = 1000) -> str:
    """Sanitize string input to prevent injection attacks"""
    if not isinstance(value, str):
        raise ValueError("Input must be a string")
    
    # Remove null bytes
    value = value.replace("\x00", "")
    
    # Limit length
    if len(value) > max_length:
        raise ValueError(f"Input exceeds maximum length of {max_length}")
    
    # Remove potentially dangerous characters
    value = re.sub(r'[<>"\']', '', value)
    
    return value.strip()


def validate_data_shape(data: Any, max_vars: int, max_samples: int):
    """Validate data dimensions for security"""
    import numpy as np
    
    if not isinstance(data, (list, np.ndarray)):
        raise ValueError("Data must be a list or numpy array")
    
    data_array = np.array(data)
    
    if data_array.ndim != 2:
        raise ValueError("Data must be 2-dimensional")
    
    n_samples, n_vars = data_array.shape
    
    if n_vars > max_vars:
        raise ValueError(f"Too many variables: {n_vars} > {max_vars}")
    
    if n_samples > max_samples:
        raise ValueError(f"Too many samples: {n_samples} > {max_samples}")
    
    return data_array
