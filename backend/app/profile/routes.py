from fastapi import APIRouter, Depends, Request, Form, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..models import User, Profile
from ..schemas import ProfileRead, ProfileUpdate
from ..dependencies import get_current_user

router = APIRouter()

# Templates will be set up in main.py
templates = None


def set_templates(template_instance):
    global templates
    templates = template_instance


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Render the dashboard with user profile"""
    # Load user's profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    # Convert skills array to comma-separated string for form display
    skills_str = ""
    if profile and profile.skills:
        skills_str = ", ".join(profile.skills)
    
    return templates.TemplateResponse(
        "dashboard/profile.html",
        {
            "request": request,
            "user": current_user,
            "profile": profile,
            "skills_str": skills_str
        }
    )


@router.post("/dashboard/profile")
async def update_profile_form(
    request: Request,
    full_name: str = Form(""),
    phone: str = Form(""),
    location: str = Form(""),
    headline: str = Form(""),
    about: str = Form(""),
    skills: str = Form(""),
    github_url: str = Form(""),
    linkedin_url: str = Form(""),
    portfolio_url: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Handle profile form submission from dashboard"""
    # Load user's profile
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    # Parse skills from comma-separated string to array
    skills_array = [s.strip() for s in skills.split(",") if s.strip()] if skills else []
    
    # Update profile fields
    if profile:
        profile.full_name = full_name or None
        profile.phone = phone or None
        profile.location = location or None
        profile.headline = headline or None
        profile.about = about or None
        profile.skills = skills_array if skills_array else None
        profile.github_url = github_url or None
        profile.linkedin_url = linkedin_url or None
        profile.portfolio_url = portfolio_url or None
    
    db.commit()
    
    # Redirect back to dashboard
    return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/me/profile", response_model=ProfileRead)
async def get_profile_json(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user profile as JSON (API endpoint)"""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if not profile:
        # Create empty profile if doesn't exist
        profile = Profile(user_id=current_user.id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    
    return profile


@router.put("/me/profile", response_model=ProfileRead)
async def update_profile_json(
    profile_update: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update user profile via JSON (API endpoint)"""
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    
    if not profile:
        # Create profile if doesn't exist
        profile = Profile(user_id=current_user.id)
        db.add(profile)
    
    # Update only provided fields
    update_data = profile_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(profile, field, value)
    
    db.commit()
    db.refresh(profile)
    
    return profile
