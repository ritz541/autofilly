from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from typing import Optional
from .database import get_db
from .models import User
from .security import verify_session_token
from .config import SESSION_COOKIE_NAME


def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> User:
    """
    Dependency to get the current authenticated user from session cookie.
    
    Raises HTTPException 401 if not authenticated.
    """
    # Get session token from cookie
    session_token = request.cookies.get(SESSION_COOKIE_NAME)
    
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    
    # Verify token and get user_id
    user_id = verify_session_token(session_token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session"
        )
    
    # Load user from database
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Optional dependency to get current user without raising exception.
    Returns None if not authenticated.
    """
    session_token = request.cookies.get(SESSION_COOKIE_NAME)
    
    if not session_token:
        return None
    
    user_id = verify_session_token(session_token)
    
    if not user_id:
        return None
    
    user = db.query(User).filter(User.id == user_id).first()
    return user
