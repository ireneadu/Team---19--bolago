from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from app.auth.router import router as auth_router
from app.collection.router import router as collection_router
from app.core.config import settings
from app.core.database import init_db
from app.core.security import get_current_user
from app.dumping.router import router as dumping_router
from app.models import User
from app.notifications.router import router as notifications_router
from app.recycling.router import router as recycling_router
from app.routing.router import router as routing_router
from app.subscriptions.router import router as subscriptions_router
from app.templating import templates


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

for router in (
    auth_router,
    subscriptions_router,
    routing_router,
    collection_router,
    dumping_router,
    recycling_router,
    notifications_router,
):
    app.include_router(router)


@app.exception_handler(StarletteHTTPException)
async def redirect_if_logged_out(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 401:
        return RedirectResponse("/login", status_code=303)
    return await http_exception_handler(request, exc)


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request, "home.html")


@app.get("/dashboard")
def dashboard(request: Request, user: User = Depends(get_current_user)):
    """Landing page after login. Show different content per user.role."""
    return templates.TemplateResponse(request, "dashboard.html", {"user": user})


@app.get("/health")
def health():
    """Health check (NFR03)."""
    return {"status": "ok"}
