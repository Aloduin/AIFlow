# AIFlow Portal Backend Closure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the current AIFlow Portal backend skeleton into a locally runnable backend closure that authenticates users, migrates PostgreSQL, uploads to RustFS through scoped presigned URLs, records auditable actions, and tracks training job state.

**Architecture:** This plan builds on branch `feature/aiflow-portal-mvp`. It keeps the portal thin: Keycloak remains the identity provider, PostgreSQL stores metadata and audit records, RustFS is accessed through S3-compatible APIs, and training execution remains abstracted behind a job state service.

**Tech Stack:** Python 3.11+, uv, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2, PostgreSQL, RustFS/S3, python-jose, httpx, boto3, pytest, ruff.

---

## Scope

This phase finishes the backend closure only. It does not build the production UI, real GPU runner, Ray/Slurm integration, or full multipart upload completion.

Target local services:

```text
PostgreSQL: localhost:5432, database aiflow, user root, password 123456
RustFS: http://localhost:9000, bucket ai-platform, access key aiflow, secret aiflow-secret
Keycloak: configurable, can be mocked in tests
```

---

## Task 1: Runtime Configuration for Local Services

**Files:**
- Modify: `aiflow-portal/.env.example`
- Create: `aiflow-portal/tests/test_config_database.py`
- Modify: `aiflow-portal/app/core/config.py`
- Modify: `aiflow-portal/docs/local-verification.md`

- [ ] **Step 1: Write config test for local PostgreSQL and RustFS defaults**

Add to `aiflow-portal/tests/test_config_database.py`:

```python
from app.core.config import get_settings


def test_settings_include_local_postgres_and_rustfs_defaults():
    settings = get_settings()

    assert settings.database_url.startswith("sqlite+pysqlite://") or "postgresql+psycopg://" in settings.database_url
    assert settings.s3_endpoint_url
    assert settings.s3_bucket == "ai-platform"
```

- [ ] **Step 2: Run the test and verify it fails if fields are missing**

Run:

```bash
cd aiflow-portal
uv run pytest tests/test_config_database.py -v
```

Expected: failure only if the required settings are not exposed.

- [ ] **Step 3: Update `.env.example`**

Set local deployment values:

```env
APP_ENV=local
DATABASE_URL=postgresql+psycopg://root:123456@localhost:5432/aiflow
REDIS_URL=redis://localhost:6379/0
KEYCLOAK_ISSUER_URL=http://localhost:8080/realms/aiflow
KEYCLOAK_AUDIENCE=aiflow-portal
S3_ENDPOINT_URL=http://localhost:9000
S3_REGION=us-east-1
S3_ACCESS_KEY_ID=aiflow
S3_SECRET_ACCESS_KEY=aiflow-secret
S3_BUCKET=ai-platform
```

- [ ] **Step 4: Update local verification docs**

Document that PostgreSQL and RustFS are expected to be running:

```markdown
## Local services

- PostgreSQL: `postgresql+psycopg://root:123456@localhost:5432/aiflow`
- RustFS endpoint: `http://localhost:9000`
- RustFS console: `http://localhost:9001`
- RustFS bucket: `ai-platform`
```

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_config_database.py -v
```

Expected: all config tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal/.env.example aiflow-portal/docs/local-verification.md aiflow-portal/tests/test_config_database.py
git commit -m "chore: align local config with postgres and rustfs"
```

---

## Task 2: Production-Ready Keycloak JWT Verification

**Files:**
- Modify: `aiflow-portal/app/core/security.py`
- Modify: `aiflow-portal/app/services/keycloak.py`
- Create: `aiflow-portal/tests/test_security_jwks.py`

- [ ] **Step 1: Write test for JWKS-backed token verification**

Create `aiflow-portal/tests/test_security_jwks.py`:

```python
from app.core.security import user_from_claims, validate_claims


def test_validate_claims_accepts_expected_issuer_and_audience():
    claims = {
        "iss": "http://localhost:8080/realms/aiflow",
        "aud": "aiflow-portal",
        "preferred_username": "alice",
        "email": "alice@example.com",
        "groups": ["/platform/admins"],
    }

    validated = validate_claims(
        claims,
        issuer="http://localhost:8080/realms/aiflow",
        audience="aiflow-portal",
    )

    assert user_from_claims(validated).username == "alice"
```

- [ ] **Step 2: Run the test and verify it fails**

Run:

```bash
uv run pytest tests/test_security_jwks.py -v
```

Expected: failure because `validate_claims` does not exist.

- [ ] **Step 3: Implement claims validation**

Add to `app/core/security.py`:

```python
from typing import Any

from fastapi import HTTPException, status


def validate_claims(claims: dict[str, Any], *, issuer: str, audience: str) -> dict[str, Any]:
    if claims.get("iss") != issuer:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token issuer")

    token_audience = claims.get("aud")
    if isinstance(token_audience, list):
        valid_audience = audience in token_audience
    else:
        valid_audience = token_audience == audience

    if not valid_audience:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token audience")

    return claims
```

- [ ] **Step 4: Add JWKS fetching and cache boundary**

Extend `app/services/keycloak.py`:

```python
from functools import cached_property


class KeycloakClient:
    ...

    async def get_jwks(self) -> dict:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(await self.get_jwks_uri())
            response.raise_for_status()
            return response.json()
```

- [ ] **Step 5: Replace unverified-only path with verified path**

Add a function that can be unit-tested separately:

```python
def decode_and_validate_token(token: str, *, key: str | dict, algorithms: list[str], issuer: str, audience: str) -> CurrentUser:
    claims = jwt.decode(token, key, algorithms=algorithms, audience=audience, issuer=issuer)
    return user_from_claims(claims)
```

Keep a clearly named MVP fallback only for tests if needed:

```python
def decode_unverified_for_tests(token: str) -> dict[str, Any]:
    return jwt.get_unverified_claims(token)
```

- [ ] **Step 6: Run auth tests**

Run:

```bash
uv run pytest tests/test_security_keycloak.py tests/test_security_jwks.py tests/test_permissions.py -v
```

Expected: all auth and permission tests pass.

- [ ] **Step 7: Commit**

```bash
git add aiflow-portal/app/core/security.py aiflow-portal/app/services/keycloak.py aiflow-portal/tests/test_security_jwks.py
git commit -m "feat: validate keycloak token claims"
```

---

## Task 3: User Sync and Current User Persistence

**Files:**
- Create: `aiflow-portal/app/services/users.py`
- Create: `aiflow-portal/schemas/user.py`
- Modify: `aiflow-portal/app/api/deps.py`
- Create: `aiflow-portal/tests/test_users.py`

- [ ] **Step 1: Write user upsert test**

Create `aiflow-portal/tests/test_users.py`:

```python
from datetime import UTC

from app.core.security import CurrentUser
from app.services.users import build_user_from_current_user


def test_build_user_from_current_user_maps_identity_fields():
    current = CurrentUser(
        username="alice",
        email="alice@example.com",
        groups=["/platform/admins"],
    )

    user = build_user_from_current_user(current)

    assert user.username == "alice"
    assert user.email == "alice@example.com"
    assert user.created_at.tzinfo == UTC
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_users.py -v
```

Expected: failure because `app.services.users` does not exist.

- [ ] **Step 3: Implement user builder and upsert service**

Create `app/services/users.py`:

```python
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import CurrentUser
from app.models.user import User


def build_user_from_current_user(current: CurrentUser) -> User:
    now = datetime.now(UTC)
    return User(
        username=current.username,
        email=current.email,
        display_name=current.username,
        created_at=now,
        updated_at=now,
    )


def upsert_user_from_current_user(db: Session, current: CurrentUser) -> User:
    existing = db.scalar(select(User).where(User.username == current.username))
    now = datetime.now(UTC)
    if existing:
        existing.email = current.email
        existing.updated_at = now
        db.commit()
        db.refresh(existing)
        return existing

    user = build_user_from_current_user(current)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

- [ ] **Step 4: Add DB-backed dependency**

In `app/api/deps.py`, add:

```python
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.users import upsert_user_from_current_user


def get_current_db_user(current: CurrentUserDep, db: Annotated[Session, Depends(get_db)]):
    return upsert_user_from_current_user(db, current)
```

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_users.py tests/test_permissions.py -v
```

Expected: tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal/app/services/users.py aiflow-portal/app/api/deps.py aiflow-portal/tests/test_users.py
git commit -m "feat: sync authenticated users"
```

---

## Task 4: RustFS Upload Session Completion and Prefix Guard

**Files:**
- Modify: `aiflow-portal/app/services/upload_sessions.py`
- Modify: `aiflow-portal/app/api/routes/upload_sessions.py`
- Modify: `aiflow-portal/app/schemas/upload_session.py`
- Create: `aiflow-portal/tests/test_upload_session_security.py`

- [ ] **Step 1: Write prefix guard tests**

Create `aiflow-portal/tests/test_upload_session_security.py`:

```python
import pytest

from app.services.upload_sessions import ensure_object_key_in_prefix


def test_ensure_object_key_in_prefix_allows_scoped_key():
    ensure_object_key_in_prefix(
        object_key="tenants/dept-a/projects/p1/raw/data/v1/file.txt",
        target_prefix="tenants/dept-a/projects/p1/raw/data/v1/",
    )


def test_ensure_object_key_in_prefix_rejects_escape():
    with pytest.raises(ValueError):
        ensure_object_key_in_prefix(
            object_key="tenants/dept-a/projects/p2/raw/data/v1/file.txt",
            target_prefix="tenants/dept-a/projects/p1/raw/data/v1/",
        )
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_upload_session_security.py -v
```

Expected: failure because `ensure_object_key_in_prefix` does not exist.

- [ ] **Step 3: Implement prefix guard**

Add to `app/services/upload_sessions.py`:

```python
def ensure_object_key_in_prefix(*, object_key: str, target_prefix: str) -> None:
    normalized_key = object_key.replace("\\", "/")
    normalized_prefix = target_prefix.replace("\\", "/")
    if ".." in normalized_key.split("/"):
        raise ValueError("object key must not contain parent directory segments")
    if not normalized_key.startswith(normalized_prefix):
        raise ValueError("object key is outside upload session prefix")
```

- [ ] **Step 4: Apply guard before presigned URL creation**

In `create_upload_url_route`, load the `UploadSession` by `session_id` and call:

```python
ensure_object_key_in_prefix(object_key=payload.object_key, target_prefix=session.target_prefix)
```

Return `404` if session is missing and `400` if key is outside prefix.

- [ ] **Step 5: Add upload completion schema**

Add:

```python
class UploadCompleteRequest(BaseModel):
    manifest_json: dict
    file_count: int
    total_bytes: int
```

- [ ] **Step 6: Add completion route**

Add:

```python
@router.post("/{session_id}/complete", response_model=UploadSessionRead)
def complete_upload_session_route(...):
    ...
```

The route should set:

```text
status = "uploaded"
manifest_json = payload.manifest_json
updated_at = now
```

It should emit `dataset.upload.complete`.

- [ ] **Step 7: Run tests**

Run:

```bash
uv run pytest tests/test_datasets_upload_sessions.py tests/test_upload_session_security.py -v
```

Expected: tests pass.

- [ ] **Step 8: Commit**

```bash
git add aiflow-portal/app/services/upload_sessions.py aiflow-portal/app/api/routes/upload_sessions.py aiflow-portal/app/schemas/upload_session.py aiflow-portal/tests/test_upload_session_security.py
git commit -m "feat: secure and complete upload sessions"
```

---

## Task 5: RustFS Smoke Test Command

**Files:**
- Create: `aiflow-portal/tests/test_s3_client.py`
- Modify: `aiflow-portal/app/services/s3_client.py`
- Modify: `aiflow-portal/docs/local-verification.md`

- [ ] **Step 1: Write S3 object key helper test**

Create `aiflow-portal/tests/test_s3_client.py`:

```python
from app.services.s3_client import normalize_s3_key


def test_normalize_s3_key_uses_forward_slashes():
    assert normalize_s3_key("a\\b\\c.txt") == "a/b/c.txt"
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_s3_client.py -v
```

Expected: failure because helper does not exist.

- [ ] **Step 3: Implement helper and smoke function**

Add to `app/services/s3_client.py`:

```python
def normalize_s3_key(key: str) -> str:
    return key.replace("\\", "/").lstrip("/")


def bucket_exists() -> bool:
    settings = get_settings()
    client = get_s3_client()
    buckets = client.list_buckets().get("Buckets", [])
    return any(bucket["Name"] == settings.s3_bucket for bucket in buckets)
```

- [ ] **Step 4: Document RustFS smoke command**

Add to local verification:

```bash
uv run python -c "from app.services.s3_client import bucket_exists; print(bucket_exists())"
```

Expected:

```text
True
```

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_s3_client.py -v
```

Expected: tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal/app/services/s3_client.py aiflow-portal/tests/test_s3_client.py aiflow-portal/docs/local-verification.md
git commit -m "feat: add rustfs smoke helpers"
```

---

## Task 6: Audit Query Filtering and Authorization Boundary

**Files:**
- Modify: `aiflow-portal/app/services/audit_events.py`
- Modify: `aiflow-portal/app/api/routes/audit_events.py`
- Modify: `aiflow-portal/app/schemas/audit_event.py`
- Create: `aiflow-portal/tests/test_audit_filters.py`

- [ ] **Step 1: Write audit filter builder test**

Create `aiflow-portal/tests/test_audit_filters.py`:

```python
from app.services.audit_events import AuditEventFilters


def test_audit_event_filters_defaults_to_limit_100():
    filters = AuditEventFilters()

    assert filters.limit == 100
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_audit_filters.py -v
```

Expected: failure because `AuditEventFilters` does not exist.

- [ ] **Step 3: Implement filters**

Add:

```python
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass
class AuditEventFilters:
    actor_username: str | None = None
    tenant_id: UUID | None = None
    project_id: UUID | None = None
    action: str | None = None
    resource_type: str | None = None
    result: str | None = None
    start_time: datetime | None = None
    end_time: datetime | None = None
    limit: int = 100
```

- [ ] **Step 4: Apply filters in query service**

Update `list_audit_events(db, filters)` to apply optional `where` clauses.

- [ ] **Step 5: Route accepts query params**

Update `/audit-events` to accept:

```text
actor_username
tenant_id
project_id
action
resource_type
result
start_time
end_time
limit
```

- [ ] **Step 6: Authorization boundary**

Only `/platform/admins` may query without a `project_id`. Non-admin users must provide `project_id`; otherwise return `403`.

- [ ] **Step 7: Run tests**

Run:

```bash
uv run pytest tests/test_audit_events.py tests/test_audit_filters.py tests/test_permissions.py -v
```

Expected: tests pass.

- [ ] **Step 8: Commit**

```bash
git add aiflow-portal/app/services/audit_events.py aiflow-portal/app/api/routes/audit_events.py aiflow-portal/app/schemas/audit_event.py aiflow-portal/tests/test_audit_filters.py
git commit -m "feat: add audit filters and access boundary"
```

---

## Task 7: Training Job State Machine

**Files:**
- Modify: `aiflow-portal/app/services/training_jobs.py`
- Modify: `aiflow-portal/app/api/routes/training_jobs.py`
- Modify: `aiflow-portal/app/schemas/training_job.py`
- Create: `aiflow-portal/tests/test_training_job_state.py`

- [ ] **Step 1: Write state transition tests**

Create `aiflow-portal/tests/test_training_job_state.py`:

```python
import pytest

from app.services.training_jobs import validate_status_transition


def test_training_job_allows_queued_to_running():
    validate_status_transition("queued", "running")


def test_training_job_rejects_succeeded_to_running():
    with pytest.raises(ValueError):
        validate_status_transition("succeeded", "running")
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_training_job_state.py -v
```

Expected: failure because `validate_status_transition` does not exist.

- [ ] **Step 3: Implement state machine**

Add:

```python
ALLOWED_TRANSITIONS = {
    "queued": {"running", "cancelled", "failed"},
    "running": {"succeeded", "failed", "cancelled"},
    "succeeded": set(),
    "failed": set(),
    "cancelled": set(),
}


def validate_status_transition(current: str, desired: str) -> None:
    if desired not in ALLOWED_TRANSITIONS.get(current, set()):
        raise ValueError(f"invalid training job transition: {current} -> {desired}")
```

- [ ] **Step 4: Add status update schema and route**

Add request:

```python
class TrainingJobStatusUpdate(BaseModel):
    status: str
    mlflow_run_id: str | None = None
    log_url: str | None = None
```

Add route:

```text
PATCH /api/training-jobs/{job_id}/status
```

The route validates transition, updates job status, emits audit event:

```text
job.start
job.complete
job.fail
job.cancel
```

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_training_job_state.py tests/test_runtimes_training_jobs.py -v
```

Expected: tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal/app/services/training_jobs.py aiflow-portal/app/api/routes/training_jobs.py aiflow-portal/app/schemas/training_job.py aiflow-portal/tests/test_training_job_state.py
git commit -m "feat: add training job state machine"
```

---

## Task 8: API Usability Pass

**Files:**
- Modify route files under `aiflow-portal/app/api/routes/`
- Modify services as needed
- Create: `aiflow-portal/app/schemas/common.py`
- Create: `aiflow-portal/tests/test_common_schemas.py`

- [ ] **Step 1: Write pagination schema test**

Create `aiflow-portal/tests/test_common_schemas.py`:

```python
from app.schemas.common import Page


def test_page_schema_wraps_items_and_total():
    page = Page(items=[{"id": "1"}], total=1)

    assert page.total == 1
    assert page.items == [{"id": "1"}]
```

- [ ] **Step 2: Run test and verify it fails**

Run:

```bash
uv run pytest tests/test_common_schemas.py -v
```

Expected: failure because common schema does not exist.

- [ ] **Step 3: Add common schemas**

Create:

```python
from typing import Any

from pydantic import BaseModel


class Page(BaseModel):
    items: list[Any]
    total: int
```

- [ ] **Step 4: Add list endpoints for core resources**

Add `GET` endpoints returning simple lists for:

```text
/api/tenants
/api/projects
/api/datasets
/api/runtime-environments
/api/training-jobs
```

Each endpoint should accept `limit: int = 100`.

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_common_schemas.py -v
uv run pytest -v
```

Expected: all tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add basic list endpoints"
```

---

## Task 9: End-to-End Backend Smoke Verification

**Files:**
- Create: `aiflow-portal/docs/backend-smoke-test.md`
- Modify: `aiflow-portal/docs/local-verification.md`

- [ ] **Step 1: Add smoke test document**

Create:

```markdown
# Backend Smoke Test

## Preconditions

- PostgreSQL container `aiflow-postgres` is running.
- RustFS container `aiflow-rustfs` is running.
- Bucket `ai-platform` exists.

## Commands

```bash
uv run alembic upgrade head
uv run pytest -v
uv run ruff check app tests
uv run python -c "from app.services.s3_client import bucket_exists; print(bucket_exists())"
```

Expected:

```text
All tests pass
All ruff checks pass
True
```
```

- [ ] **Step 2: Run full verification**

Run:

```bash
uv run pytest -v
uv run ruff check app tests
uv run python -c "from app.services.s3_client import bucket_exists; print(bucket_exists())"
```

Expected:

```text
tests pass
ruff passes
True
```

- [ ] **Step 3: Commit**

```bash
git add aiflow-portal/docs/backend-smoke-test.md aiflow-portal/docs/local-verification.md
git commit -m "docs: add backend smoke verification"
```

---

## Completion Criteria

- `uv run pytest -v` passes.
- `uv run ruff check app tests` passes.
- Alembic migration applies to local PostgreSQL.
- RustFS bucket smoke check returns `True`.
- Upload presigned URL route rejects object keys outside session prefix.
- Upload session completion writes manifest data.
- Audit events can be filtered.
- Training job state transitions are validated.
- Branch is pushed to remote.

## Follow-Up After This Phase

After backend closure, the next plan should be one of:

1. Minimal internal UI, likely FastAPI templates/HTMX or React depending on team preference.
2. Docker runner integration for actual training command execution.
3. RustFS multipart upload completion and checksum verification.
4. Headscale/Keycloak deployment automation.
