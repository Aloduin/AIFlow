from fastapi import APIRouter

from app.api.routes import (
    audit_events,
    datasets,
    downloads,
    health,
    integrations,
    models,
    project_memberships,
    projects,
    runtimes,
    tenants,
    training_jobs,
    upload_sessions,
)

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
api_router.include_router(tenants.router)
api_router.include_router(projects.router)
api_router.include_router(project_memberships.router)
api_router.include_router(datasets.router)
api_router.include_router(upload_sessions.router)
api_router.include_router(downloads.router)
api_router.include_router(runtimes.router)
api_router.include_router(training_jobs.router)
api_router.include_router(models.router)
api_router.include_router(integrations.router)
