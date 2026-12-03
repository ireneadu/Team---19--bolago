from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.auth import service
from app.core import crypto
from app.core.database import get_db
from app.templating import templates

router = APIRouter(tags=["auth"])


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "auth/login.html", {"error": None})


@router.post("/login")
def login(request: Request, phone: str = Form(...), db: Session = Depends(get_db)):
    phone = crypto.normalize_phone(phone)
    request.session.pop("pending_signup", None)
    request.session["pending_phone"] = phone
    # Same answer whether or not the number exists, so nobody can probe for accounts
    if service.get_user_by_phone(db, phone) and not service.request_otp(db, phone):
        return templates.TemplateResponse(
            request,
            "auth/login.html",
            {"error": "Too many tries. Try again in 15 minutes."},
            status_code=429,
        )
    return RedirectResponse("/verify", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request, "auth/register.html", {"error": None})


@router.post("/register")
def register(
    request: Request,
    full_name: str = Form(...),
    phone: str = Form(...),
    consent: bool = Form(False),
    db: Session = Depends(get_db),
):
    error = None
    if not consent:
        error = "Please accept the data consent to register"
    elif service.get_user_by_phone(db, phone):
        error = "This number is already registered. Please log in."
    elif not service.request_otp(db, phone):
        error = "Too many tries. Try again in 15 minutes."
    if error:
        return templates.TemplateResponse(
            request, "auth/register.html", {"error": error}, status_code=400
        )
    request.session["pending_phone"] = crypto.normalize_phone(phone)
    request.session["pending_signup"] = {"full_name": full_name}
    return RedirectResponse("/verify", status_code=303)


@router.get("/verify")
def verify_page(request: Request):
    if not request.session.get("pending_phone"):
        return RedirectResponse("/login", status_code=303)
    return templates.TemplateResponse(request, "auth/verify.html", {"error": None})


@router.post("/verify")
def verify(request: Request, code: str = Form(...), db: Session = Depends(get_db)):
    phone = request.session.get("pending_phone")
    if not phone:
        return RedirectResponse("/login", status_code=303)
    if not service.verify_otp(db, phone, code):
        return templates.TemplateResponse(
            request, "auth/verify.html", {"error": "Wrong or expired code"}, status_code=400
        )
    user = service.get_user_by_phone(db, phone)
    if user is None:
        signup = request.session.get("pending_signup")
        if not signup:
            return RedirectResponse("/register", status_code=303)
        user = service.create_household_user(db, signup["full_name"], phone)
    request.session.pop("pending_phone", None)
    request.session.pop("pending_signup", None)
    request.session["user_id"] = user.id
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/login", status_code=303)
