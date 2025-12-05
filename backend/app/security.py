from passlib.context import CryptContext
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from datetime import datetime, timedelta
from typing import Optional
from .config import SECRET_KEY, SESSION_EXPIRE_HOURS

# Password hashing context; bcrypt_sha256 avoids the 72-byte input limit
pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")

# Session serializer
serializer = URLSafeTimedSerializer(SECRET_KEY)


def hash_password(password: str) -> str:
    """Hash a plain text password."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain text password against a hashed password."""
    return pwd_context.verify(plain_password, hashed_password)


def create_session_token(user_id: str) -> str:
    """
    Create a signed session token for a user.
    
    Args:
        user_id: The user's UUID as a string
        
    Returns:
        A signed token string
    """
    return serializer.dumps({"user_id": user_id})


def verify_session_token(token: str) -> Optional[str]:
    """
    Verify a session token and return the user_id if valid.
    
    Args:
        token: The signed token string
        
    Returns:
        The user_id if valid, None otherwise
    """
    try:
        # Max age in seconds
        max_age = SESSION_EXPIRE_HOURS * 3600
        data = serializer.loads(token, max_age=max_age)
        return data.get("user_id")
    except (BadSignature, SignatureExpired):
        return None
