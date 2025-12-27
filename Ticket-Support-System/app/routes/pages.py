from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path

router = APIRouter(tags=["pages"])

# Template directory
TEMPLATE_DIR = Path(__file__).parent.parent.parent / "templates"


@router.get("/", response_class=HTMLResponse)
async def dashboard():
    """Serve the dashboard page"""
    with open(TEMPLATE_DIR / "dashboard.html", "r") as f:
        return f.read()


@router.get("/add-ticket", response_class=HTMLResponse)
async def add_ticket_page():
    """Serve the add ticket page"""
    with open(TEMPLATE_DIR / "add_ticket.html", "r") as f:
        return f.read()


@router.get("/edit-ticket/{ticket_id}", response_class=HTMLResponse)
async def edit_ticket_page(ticket_id: int):
    """Serve the edit ticket page"""
    with open(TEMPLATE_DIR / "edit_ticket.html", "r") as f:
        return f.read()


@router.get("/view-ticket/{ticket_id}", response_class=HTMLResponse)
async def view_ticket_page(ticket_id: int):
    """Serve the view ticket page"""
    with open(TEMPLATE_DIR / "view_ticket.html", "r") as f:
        return f.read()


@router.get("/login", response_class=HTMLResponse)
async def login_page():
    """Serve the login page"""
    with open(TEMPLATE_DIR / "login.html", "r") as f:
        return f.read()


@router.get("/register-company", response_class=HTMLResponse)
async def register_company_page():
    """Serve the company registration page"""
    with open(TEMPLATE_DIR / "register_company.html", "r") as f:
        return f.read()


@router.get("/register-user", response_class=HTMLResponse)
async def register_user_page():
    """Serve the user registration page"""
    with open(TEMPLATE_DIR / "register_user.html", "r") as f:
        return f.read()
