from fastapi import APIRouter

from app.api.routes import audit_events, health

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
