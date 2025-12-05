from fastapi import FastAPI, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import os

from app.database import get_db
from app.dependencies import get_current_user_optional
from app.models import User

# Import routers
from app.auth import routes as auth_routes
from app.profile import routes as profile_routes
from app.tokens import routes as token_routes

# Create FastAPI app
app = FastAPI(
    title="Autofilly",
    description="Job application autofill system",
    version="1.0.0"
)

# Get the absolute path to the app directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Mount static files
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")

# Configure Jinja2 templates
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

# Set templates in route modules
auth_routes.set_templates(templates)
profile_routes.set_templates(templates)
token_routes.set_templates(templates)

# Include routers
app.include_router(auth_routes.router, prefix="/auth", tags=["Authentication"])
app.include_router(profile_routes.router, tags=["Profile"])
app.include_router(token_routes.router, tags=["Tokens"])


@app.get("/")
async def root(
    request: Request,
    current_user: User = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """
    Root route - redirect to dashboard if logged in, otherwise to login page
    """
    if current_user:
        return RedirectResponse(url="/dashboard")
    else:
        return RedirectResponse(url="/auth/login")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
