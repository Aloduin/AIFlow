# Local Verification

## Start dependencies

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
