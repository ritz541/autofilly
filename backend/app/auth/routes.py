from fastapi import APIRouter, Depends, HTTPException, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Profile
from ..schemas import UserCreate, UserLogin
from ..security import hash_password, verify_password, create_session_token
from ..config import SESSION_COOKIE_NAME, SESSION_EXPIRE_HOURS
from datetime import timedelta

router = APIRouter()

# Templates will be set up in main.py
templates = None


def set_templates(template_instance):
    global templates
    templates = template_instance


@router.get("/signup", response_class=HTMLResponse)
async def signup_page(request: Request):
    """Render the signup page"""
    return templates.TemplateResponse("auth/signup.html", {"request": request})


@router.post("/signup")
async def signup(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Handle user signup"""
    # Validate passwords match
    if password != confirm_password:
        return templates.TemplateResponse(
            "auth/signup.html",
            {"request": request, "error": "Passwords do not match"}
        )
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        return templates.TemplateResponse(
            "auth/signup.html",
            {"request": request, "error": "Email already registered"}
        )
    
    # Create new user
    hashed_password = hash_password(password)
    new_user = User(
        email=email,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create empty profile for the user
    new_profile = Profile(user_id=new_user.id)
    db.add(new_profile)
    db.commit()
    
    # Create session token
    session_token = create_session_token(str(new_user.id))
    
    # Redirect to dashboard with session cookie
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_token,
        httponly=True,
        max_age=SESSION_EXPIRE_HOURS * 3600,
        samesite="lax"
    )
    
    return response


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Render the login page"""
    return templates.TemplateResponse("auth/login.html", {"request": request})


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """Handle user login"""
    # Find user by email
    user = db.query(User).filter(User.email == email).first()
    
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            "auth/login.html",
            {"request": request, "error": "Invalid email or password"}
        )
    
    # Create session token
    session_token = create_session_token(str(user.id))
    
    # Redirect to dashboard with session cookie
    response = RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_token,
        httponly=True,
        max_age=SESSION_EXPIRE_HOURS * 3600,
        samesite="lax"
    )
    
    return response


@router.get("/logout")
async def logout():
    """Handle user logout"""
    response = RedirectResponse(url="/auth/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie(key=SESSION_COOKIE_NAME)
    return response
