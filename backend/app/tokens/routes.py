from fastapi import APIRouter, Depends, Request, Form, Query, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from typing import Optional
import secrets
from ..database import get_db
from ..models import User, ApiToken, Profile
from ..schemas import TokenCreate, TokenRead, ProfileForExtension
from ..dependencies import get_current_user

router = APIRouter()

# Templates will be set up in main.py
templates = None


def set_templates(template_instance):
    global templates
    templates = template_instance


@router.get("/tokens", response_class=HTMLResponse)
async def tokens_page(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Render the tokens management page"""
    # Load user's tokens
    tokens = db.query(ApiToken).filter(ApiToken.user_id == current_user.id).order_by(ApiToken.created_at.desc()).all()
    
    # Check if there's a newly created token in query params
    new_token = request.query_params.get("new_token")
    
    return templates.TemplateResponse(
        "dashboard/tokens.html",
        {
            "request": request,
            "user": current_user,
            "tokens": tokens,
            "new_token": new_token
        }
    )


@router.post("/tokens/create")
async def create_token(
    request: Request,
    description: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate a new API token"""
    # Generate random token
    token_string = secrets.token_urlsafe(32)
    
    # Create new token in database
    new_token = ApiToken(
        user_id=current_user.id,
        token=token_string,
        description=description or "API Token",
        is_active=True
    )
    db.add(new_token)
    db.commit()
    
    # Redirect back to tokens page with new token displayed
    return RedirectResponse(
        url=f"/tokens?new_token={token_string}",
        status_code=status.HTTP_303_SEE_OTHER
    )


@router.post("/tokens/{token_id}/deactivate")
async def deactivate_token(
    token_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deactivate an API token"""
    # Find token
    token = db.query(ApiToken).filter(
        ApiToken.id == token_id,
        ApiToken.user_id == current_user.id
    ).first()
    
    if not token:
        raise HTTPException(status_code=404, detail="Token not found")
    
    # Deactivate it
    token.is_active = False
    db.commit()
    
    # Redirect back to tokens page
    return RedirectResponse(url="/tokens", status_code=status.HTTP_303_SEE_OTHER)


# Extension-facing endpoint (public, no session auth)
@router.get("/ext/profile", response_model=ProfileForExtension)
async def get_profile_for_extension(
    token: str = Query(..., description="API token for authentication"),
    db: Session = Depends(get_db)
):
    """
    Get user profile data for browser extension.
    Authentication via API token query parameter.
    """
    # Look up token
    api_token = db.query(ApiToken).filter(
        ApiToken.token == token,
        ApiToken.is_active == True
    ).first()
    
    if not api_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive token"
        )
    
    # Get associated user and profile
    user = db.query(User).filter(User.id == api_token.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    profile = db.query(Profile).filter(Profile.user_id == user.id).first()
    if not profile:
        # Return minimal profile with just email
        return ProfileForExtension(email=user.email)
    
    # Build response with profile data
    return ProfileForExtension(
        full_name=profile.full_name,
        email=user.email,
        phone=profile.phone,
        location=profile.location,
        headline=profile.headline,
        about=profile.about,
        skills=profile.skills,
        github_url=profile.github_url,
        linkedin_url=profile.linkedin_url,
        portfolio_url=profile.portfolio_url
    )
