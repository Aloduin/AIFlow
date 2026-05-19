from fastapi import APIRouter

from app.api.routes import audit_events, health, projects, tenants

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
api_router.include_router(tenants.router)
api_router.include_router(projects.router)
