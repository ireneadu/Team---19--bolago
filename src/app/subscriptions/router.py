from fastapi import APIRouter

router = APIRouter(prefix="/subscriptions", tags=["subscriptions"])

# TODO: add routes. Protect with Depends(require_role("...")) from app.core.permissions
