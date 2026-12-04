from fastapi import APIRouter

router = APIRouter(prefix="/dumping", tags=["dumping"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
