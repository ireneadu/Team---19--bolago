from fastapi import APIRouter

router = APIRouter(prefix="/collection", tags=["collection"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
