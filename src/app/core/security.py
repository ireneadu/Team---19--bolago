import bcrypt
from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User


def hash_secret(value: str) -> str:
    """Hash a secret such as an SMS code. Never store these as plain text."""
    return bcrypt.hashpw(value.encode(), bcrypt.gensalt()).decode()


def verify_secret(value: str, hashed: str) -> bool:
    return bcrypt.checkpw(value.encode(), hashed.encode())


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """The logged-in user, or 401 (main.py turns a 401 into a redirect to /login)."""
    user_id = request.session.get("user_id")
    user = db.get(User, user_id) if user_id else None
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Not logged in")
    return user
