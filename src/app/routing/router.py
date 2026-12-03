from fastapi import APIRouter

router = APIRouter(prefix="/routing", tags=["routing"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
