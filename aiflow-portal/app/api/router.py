from fastapi import APIRouter

from app.api.routes import audit_events, datasets, health, projects, tenants, upload_sessions

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
api_router.include_router(tenants.router)
api_router.include_router(projects.router)
api_router.include_router(datasets.router)
api_router.include_router(upload_sessions.router)
