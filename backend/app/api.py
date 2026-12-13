from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.bookings.router import history_router as bookings_history_router
from app.modules.bookings.router import router as bookings_router
from app.modules.events.router import admin_router as events_admin_router
from app.modules.events.router import public_router as events_public_router
from app.modules.events.router import router as events_router

api_router = APIRouter(prefix="/api")
api_router.include_router(auth_router)
api_router.include_router(events_public_router)
api_router.include_router(events_router)
api_router.include_router(events_admin_router)
api_router.include_router(bookings_router)
api_router.include_router(bookings_history_router)
