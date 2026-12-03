from fastapi import APIRouter

router = APIRouter(prefix="/notifications", tags=["notifications"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
