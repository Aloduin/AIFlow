# Local Verification

## Local services

- PostgreSQL: `postgresql+psycopg://root:123456@localhost:5432/aiflow`
- RustFS endpoint: `http://localhost:9000`
- RustFS console: `http://localhost:9001`
- RustFS bucket: `ai-platform`

## Start dependencies

Create a local environment file:

```powershell
Copy-Item .env.example .env
```

```bash
docker compose up -d postgres redis
```

## Run migrations

```bash
uv run alembic upgrade head
```

## Run API

```bash
uv run uvicorn app.main:app --reload
```

## Check health

```bash
curl http://localhost:8000/api/health
```

Expected:

```json
{"status":"ok","service":"aiflow-portal"}
```

## Check RustFS bucket

```bash
uv run python -c "from app.services.s3_client import bucket_exists; print(bucket_exists())"
```

Expected:

```text
True
```

For the full backend checklist, see [Backend Smoke Test](backend-smoke-test.md).
