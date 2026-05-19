# Backend Smoke Test

This checklist verifies the portal backend against the local PostgreSQL and RustFS services.

## Services

- PostgreSQL: `localhost:5432`, database `aiflow`, user `root`
- RustFS S3 API: `http://localhost:9000`
- RustFS console: `http://localhost:9001`
- RustFS bucket: `ai-platform`

## Environment

```powershell
Copy-Item .env.example .env -Force
```

## Database Migration

```powershell
uv run alembic upgrade head
```

Expected: Alembic applies `20260519_0001_create_core_portal_tables`.

## Test Suite

```powershell
uv run pytest -v
uv run ruff check app tests
```

Expected: all tests pass and Ruff reports no findings.

## RustFS Bucket Check

```powershell
uv run python -c "from app.services.s3_client import bucket_exists; print(bucket_exists())"
```

Expected:

```text
True
```

## API Health

```powershell
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then in another shell:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/health
```

Expected:

```json
{"status":"ok","service":"aiflow-portal"}
```

## New MVP Endpoints

Project membership management:

```text
GET  /api/project-memberships?project_id=<uuid>
POST /api/project-memberships
```

Registered model management:

```text
GET   /api/models?project_id=<uuid>
POST  /api/models
PATCH /api/models/<model_id>/status
```

Dataset transfer closure:

```text
POST /api/upload-sessions/<session_id>/verify
POST /api/downloads/presigned-get
```

Expected audit actions:

```text
project.member.add
model.register
model.status.update
model.approve
model.archive
dataset.upload.verify
dataset.upload.fail
dataset.download_url.create
```
