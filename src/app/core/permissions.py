from fastapi import Depends, HTTPException

from app.core.security import get_current_user
from app.models import User


def require_role(*roles: str):
    """Role check (NFR06). Use as: user = Depends(require_role("collector", "admin"))"""

    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Not allowed")
        return user

    return checker
