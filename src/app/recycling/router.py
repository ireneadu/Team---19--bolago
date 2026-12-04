from fastapi import APIRouter

router = APIRouter(prefix="/recycling", tags=["recycling"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
