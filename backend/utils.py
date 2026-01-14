"""
Utility functions for the backend
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional
import json
import logging

logger = logging.getLogger(__name__)

class SecurityUtils:
    """Security utilities"""
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password"""
        salt = secrets.token_hex(32)
        pwd_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode(),
            100000
        )
        return f"{salt}${pwd_hash.hex()}"
    
    @staticmethod
    def verify_password(password: str, hash_password: str) -> bool:
        """Verify a password against its hash"""
        try:
            salt, pwd_hash = hash_password.split('$')
            new_hash = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt.encode(),
                100000
            )
            return new_hash.hex() == pwd_hash
        except:
            return False
    
    @staticmethod
    def generate_token() -> str:
        """Generate a secure random token"""
        return secrets.token_urlsafe(32)

class DateTimeUtils:
    """DateTime utilities"""
    
    @staticmethod
    def get_utc_now() -> datetime:
        """Get current UTC datetime"""
        return datetime.utcnow()
    
    @staticmethod
    def get_expiry_time(minutes: int) -> datetime:
        """Get expiry time"""
        return datetime.utcnow() + timedelta(minutes=minutes)
    
    @staticmethod
    def is_expired(expiry_time: datetime) -> bool:
        """Check if a time has expired"""
        return datetime.utcnow() > expiry_time

class ValidationUtils:
    """Validation utilities"""
    
    @staticmethod
    def validate_fighter_name(name: str) -> bool:
        """Validate fighter name"""
        if not name or len(name) < 2:
            return False
        if len(name) > 255:
            return False
        return True
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_confidence(confidence: float) -> bool:
        """Validate confidence value"""
        return 0 <= confidence <= 1

class JSONUtils:
    """JSON utilities"""
    
    @staticmethod
    def safe_json_dumps(obj) -> str:
        """Safely convert object to JSON string"""
        try:
            return json.dumps(obj, default=str)
        except Exception as e:
            logger.error(f"JSON serialization error: {e}")
            return "{}"
    
    @staticmethod
    def safe_json_loads(json_str: str) -> dict:
        """Safely parse JSON string"""
        try:
            return json.loads(json_str)
        except Exception as e:
            logger.error(f"JSON parsing error: {e}")
            return {}

class PaginationUtils:
    """Pagination utilities"""
    
    @staticmethod
    def validate_pagination(skip: int, limit: int) -> tuple:
        """Validate and fix pagination parameters"""
        skip = max(0, skip)
        limit = max(1, min(limit, 100))  # Max 100 per page
        return skip, limit
    
    @staticmethod
    def get_offset_limit(page: int, page_size: int) -> tuple:
        """Convert page number to offset and limit"""
        page = max(1, page)
        page_size = max(1, min(page_size, 100))
        offset = (page - 1) * page_size
        return offset, page_size

class CacheUtils:
    """Simple cache utilities"""
    
    _cache = {}
    
    @classmethod
    def set(cls, key: str, value, ttl: int = 3600):
        """Set cache value with TTL"""
        expiry = datetime.utcnow() + timedelta(seconds=ttl)
        cls._cache[key] = {
            "value": value,
            "expiry": expiry
        }
    
    @classmethod
    def get(cls, key: str):
        """Get cache value"""
        if key not in cls._cache:
            return None
        
        item = cls._cache[key]
        if datetime.utcnow() > item["expiry"]:
            del cls._cache[key]
            return None
        
        return item["value"]
    
    @classmethod
    def invalidate(cls, key: str = None):
        """Invalidate cache"""
        if key:
            cls._cache.pop(key, None)
        else:
            cls._cache.clear()
