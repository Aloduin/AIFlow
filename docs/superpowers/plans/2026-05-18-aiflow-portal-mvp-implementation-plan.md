# AIFlow Portal MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first runnable AIFlow Portal MVP backend and minimal web/API surface for tenants, projects, datasets, remote upload sessions, runtime environments, training jobs, and audit events.

**Architecture:** The MVP is a Python FastAPI application backed by PostgreSQL, SQLAlchemy 2.x, Alembic, and Keycloak OIDC. The portal remains thin: it stores metadata, evaluates project-scoped RBAC, creates S3-compatible upload sessions, records audit events, and links to external systems instead of replacing them.

**Tech Stack:** Python 3.11+, uv, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2, PostgreSQL, Redis, boto3, httpx, pytest, Docker Compose.

---

## File Structure

Create this structure:

```text
aiflow-portal/
  pyproject.toml
  README.md
  .env.example
  docker-compose.yml
  Dockerfile
  alembic.ini
  alembic/
    env.py
    versions/
  app/
    __init__.py
    main.py
    core/
      __init__.py
      config.py
      database.py
      security.py
      permissions.py
      audit.py
    models/
      __init__.py
      base.py
      user.py
      tenant.py
      project.py
      dataset.py
      upload_session.py
      runtime.py
      training_job.py
      model_registry.py
      integration.py
      audit_event.py
    schemas/
      __init__.py
      common.py
      tenant.py
      project.py
      dataset.py
      upload_session.py
      runtime.py
      training_job.py
      model_registry.py
      integration.py
      audit_event.py
    api/
      __init__.py
      deps.py
      router.py
      routes/
        __init__.py
        health.py
        tenants.py
        projects.py
        datasets.py
        upload_sessions.py
        runtimes.py
        training_jobs.py
        models.py
        audit_events.py
        integrations.py
    services/
      __init__.py
      tenants.py
      projects.py
      datasets.py
      upload_sessions.py
      runtimes.py
      training_jobs.py
      audit_events.py
      integrations.py
      s3_client.py
      keycloak.py
  tests/
    conftest.py
    test_health.py
    test_permissions.py
    test_audit_events.py
    test_tenants_projects.py
    test_datasets_upload_sessions.py
    test_runtimes_training_jobs.py
```

Responsibilities:

- `app/core/config.py`: environment settings.
- `app/core/database.py`: SQLAlchemy engine, session dependency, metadata.
- `app/core/security.py`: Keycloak JWT validation and current-user extraction.
- `app/core/permissions.py`: project-scoped RBAC helpers.
- `app/core/audit.py`: audit event helper.
- `app/models/*`: SQLAlchemy tables.
- `app/schemas/*`: Pydantic request and response models.
- `app/services/*`: business logic and external system adapters.
- `app/api/routes/*`: FastAPI route handlers.
- `tests/*`: focused backend tests.

---

### Task 1: Bootstrap FastAPI Project

**Files:**
- Create: `aiflow-portal/pyproject.toml`
- Create: `aiflow-portal/README.md`
- Create: `aiflow-portal/.env.example`
- Create: `aiflow-portal/app/__init__.py`
- Create: `aiflow-portal/app/main.py`
- Create: `aiflow-portal/app/api/__init__.py`
- Create: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/app/api/routes/__init__.py`
- Create: `aiflow-portal/app/api/routes/health.py`
- Create: `aiflow-portal/tests/conftest.py`
- Create: `aiflow-portal/tests/test_health.py`

- [ ] **Step 1: Write the health test**

Create `aiflow-portal/tests/test_health.py`:

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_returns_ok():
    client = TestClient(app)
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "aiflow-portal"}
```

- [ ] **Step 2: Add project dependencies**

Create `aiflow-portal/pyproject.toml`:

```toml
[project]
name = "aiflow-portal"
version = "0.1.0"
description = "Thin management portal for the AIFlow internal AI platform"
requires-python = ">=3.11"
dependencies = [
  "fastapi>=0.111.0",
  "uvicorn[standard]>=0.30.0",
  "pydantic-settings>=2.3.0",
  "sqlalchemy>=2.0.30",
  "alembic>=1.13.1",
  "psycopg[binary]>=3.1.19",
  "python-jose[cryptography]>=3.3.0",
  "httpx>=0.27.0",
  "boto3>=1.34.0",
  "redis>=5.0.0",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.2.0",
  "pytest-asyncio>=0.23.0",
  "ruff>=0.4.0",
]

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.ruff]
line-length = 100
target-version = "py311"
```

- [ ] **Step 3: Implement the health route**

Create `aiflow-portal/app/api/routes/health.py`:

```python
from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "aiflow-portal"}
```

Create `aiflow-portal/app/api/router.py`:

```python
from fastapi import APIRouter

from app.api.routes import health

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
```

Create `aiflow-portal/app/main.py`:

```python
from fastapi import FastAPI

from app.api.router import api_router

app = FastAPI(title="AIFlow Portal", version="0.1.0")
app.include_router(api_router)
```

Create empty package files:

```python
# app/__init__.py
```

```python
# app/api/__init__.py
```

```python
# app/api/routes/__init__.py
```

- [ ] **Step 4: Add local environment docs**

Create `aiflow-portal/.env.example`:

```env
APP_ENV=local
DATABASE_URL=postgresql+psycopg://aiflow:aiflow@localhost:5432/aiflow
REDIS_URL=redis://localhost:6379/0
KEYCLOAK_ISSUER_URL=http://localhost:8080/realms/aiflow
KEYCLOAK_AUDIENCE=aiflow-portal
S3_ENDPOINT_URL=http://localhost:9000
S3_REGION=us-east-1
S3_ACCESS_KEY_ID=aiflow
S3_SECRET_ACCESS_KEY=aiflow-secret
S3_BUCKET=ai-platform
```

Create `aiflow-portal/README.md`:

```markdown
# AIFlow Portal

Thin management portal for the AIFlow internal AI platform.

## Local Development

```bash
uv sync --extra dev
uv run pytest
uv run uvicorn app.main:app --reload
```
```

- [ ] **Step 5: Run the health test**

Run:

```bash
cd aiflow-portal
uv run pytest tests/test_health.py -v
```

Expected:

```text
tests/test_health.py::test_health_returns_ok PASSED
```

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: bootstrap aiflow portal fastapi app"
```

---

### Task 2: Add Configuration, Database, and Docker Compose

**Files:**
- Create: `aiflow-portal/app/core/__init__.py`
- Create: `aiflow-portal/app/core/config.py`
- Create: `aiflow-portal/app/core/database.py`
- Create: `aiflow-portal/app/models/__init__.py`
- Create: `aiflow-portal/app/models/base.py`
- Create: `aiflow-portal/alembic.ini`
- Create: `aiflow-portal/alembic/env.py`
- Create: `aiflow-portal/docker-compose.yml`
- Create: `aiflow-portal/Dockerfile`
- Modify: `aiflow-portal/tests/conftest.py`

- [ ] **Step 1: Add settings tests**

Create or update `aiflow-portal/tests/conftest.py`:

```python
import os

os.environ.setdefault("DATABASE_URL", "sqlite+pysqlite:///:memory:")
os.environ.setdefault("KEYCLOAK_ISSUER_URL", "http://keycloak/realms/aiflow")
os.environ.setdefault("KEYCLOAK_AUDIENCE", "aiflow-portal")
```

- [ ] **Step 2: Add settings implementation**

Create `aiflow-portal/app/core/config.py`:

```python
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "local"
    database_url: str
    redis_url: str = "redis://localhost:6379/0"
    keycloak_issuer_url: str
    keycloak_audience: str
    s3_endpoint_url: str = "http://localhost:9000"
    s3_region: str = "us-east-1"
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    s3_bucket: str = "ai-platform"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
```

Create `aiflow-portal/app/core/database.py`:

```python
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Create `aiflow-portal/app/models/base.py`:

```python
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
```

Create empty package files:

```python
# app/core/__init__.py
```

```python
# app/models/__init__.py
```

- [ ] **Step 3: Configure Alembic**

Create `aiflow-portal/alembic.ini`:

```ini
[alembic]
script_location = alembic
prepend_sys_path = .

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
```

Create `aiflow-portal/alembic/env.py`:

```python
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.models.base import Base

config = context.config
fileConfig(config.config_file_name)

settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 4: Add Docker files**

Create `aiflow-portal/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY pyproject.toml README.md ./
RUN pip install --no-cache-dir -e .

COPY app ./app
COPY alembic.ini ./alembic.ini
COPY alembic ./alembic

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Create `aiflow-portal/docker-compose.yml`:

```yaml
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_USER: aiflow
      POSTGRES_PASSWORD: aiflow
      POSTGRES_DB: aiflow
    ports:
      - "5432:5432"
    volumes:
      - postgres-data:/var/lib/postgresql/data

  redis:
    image: redis:7
    ports:
      - "6379:6379"

  portal:
    build: .
    env_file:
      - .env
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis

volumes:
  postgres-data:
```

- [ ] **Step 5: Run tests**

Run:

```bash
cd aiflow-portal
uv run pytest -v
```

Expected: all existing tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add configuration database and compose setup"
```

---

### Task 3: Add Core Database Models and Migrations

**Files:**
- Create: `aiflow-portal/app/models/user.py`
- Create: `aiflow-portal/app/models/tenant.py`
- Create: `aiflow-portal/app/models/project.py`
- Create: `aiflow-portal/app/models/dataset.py`
- Create: `aiflow-portal/app/models/upload_session.py`
- Create: `aiflow-portal/app/models/runtime.py`
- Create: `aiflow-portal/app/models/training_job.py`
- Create: `aiflow-portal/app/models/model_registry.py`
- Create: `aiflow-portal/app/models/integration.py`
- Create: `aiflow-portal/app/models/audit_event.py`
- Modify: `aiflow-portal/app/models/__init__.py`
- Create: Alembic revision under `aiflow-portal/alembic/versions/`
- Create: `aiflow-portal/tests/test_model_metadata.py`

- [ ] **Step 1: Write metadata test**

Create `aiflow-portal/tests/test_model_metadata.py`:

```python
from app.models.base import Base


def test_expected_tables_are_registered():
    expected = {
        "users",
        "tenants",
        "projects",
        "project_memberships",
        "datasets",
        "dataset_versions",
        "upload_sessions",
        "runtime_environments",
        "training_jobs",
        "registered_models",
        "integration_resources",
        "audit_events",
    }

    assert expected.issubset(set(Base.metadata.tables.keys()))
```

- [ ] **Step 2: Add user, tenant, and project models**

Create `aiflow-portal/app/models/user.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(255))
    email: Mapped[str | None] = mapped_column(String(320))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/tenant.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="active")
    created_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/project.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (UniqueConstraint("tenant_id", "slug", name="uq_projects_tenant_slug"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(120), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(40), nullable=False, default="active")
    s3_prefix: Mapped[str] = mapped_column(String(1024), nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class ProjectMembership(Base):
    __tablename__ = "project_memberships"
    __table_args__ = (
        UniqueConstraint("project_id", "user_id", "role", name="uq_project_membership_role"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    role: Mapped[str] = mapped_column(String(60), nullable=False)
    created_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

- [ ] **Step 3: Add dataset and upload models**

Create `aiflow-portal/app/models/dataset.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Dataset(Base):
    __tablename__ = "datasets"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    sensitivity_level: Mapped[str] = mapped_column(String(60), nullable=False)
    owner_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class DatasetVersion(Base):
    __tablename__ = "dataset_versions"
    __table_args__ = (UniqueConstraint("dataset_id", "version", name="uq_dataset_versions_dataset_version"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("datasets.id"), nullable=False)
    version: Mapped[str] = mapped_column(String(80), nullable=False)
    data_class: Mapped[str] = mapped_column(String(60), nullable=False)
    storage_uri: Mapped[str] = mapped_column(String(2048), nullable=False)
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    file_count: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    total_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/upload_session.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UploadSession(Base):
    __tablename__ = "upload_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_version_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    upload_mode: Mapped[str] = mapped_column(String(60), nullable=False)
    target_prefix: Mapped[str] = mapped_column(String(2048), nullable=False)
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expected_file_count: Mapped[int | None] = mapped_column(BigInteger)
    expected_total_bytes: Mapped[int | None] = mapped_column(BigInteger)
    manifest_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

- [ ] **Step 4: Add runtime, job, model, integration, and audit models**

Create `aiflow-portal/app/models/runtime.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class RuntimeEnvironment(Base):
    __tablename__ = "runtime_environments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    image_digest: Mapped[str] = mapped_column(String(512), nullable=False)
    cuda_version: Mapped[str | None] = mapped_column(String(80))
    python_version: Mapped[str | None] = mapped_column(String(80))
    pytorch_version: Mapped[str | None] = mapped_column(String(80))
    tensorflow_version: Mapped[str | None] = mapped_column(String(80))
    base_os: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/training_job.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class TrainingJob(Base):
    __tablename__ = "training_jobs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    submitted_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    git_repo: Mapped[str] = mapped_column(String(1024), nullable=False)
    git_commit: Mapped[str] = mapped_column(String(80), nullable=False)
    image_digest: Mapped[str] = mapped_column(String(512), nullable=False)
    dataset_version_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"))
    runtime_environment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("runtime_environments.id"))
    network_profile: Mapped[str] = mapped_column(String(60), nullable=False, default="offline")
    proxy_profile_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True))
    dependency_lock_uri: Mapped[str | None] = mapped_column(String(2048))
    model_cache_uri: Mapped[str | None] = mapped_column(String(2048))
    command: Mapped[str] = mapped_column(Text, nullable=False)
    parameters_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    gpu_count: Mapped[int] = mapped_column(Integer, nullable=False)
    cpu_limit: Mapped[str | None] = mapped_column(String(40))
    memory_limit: Mapped[str | None] = mapped_column(String(40))
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    mlflow_run_id: Mapped[str | None] = mapped_column(String(255))
    log_url: Mapped[str | None] = mapped_column(String(2048))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/model_registry.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class RegisteredModel(Base):
    __tablename__ = "registered_models"
    __table_args__ = (UniqueConstraint("project_id", "name", "version", name="uq_models_project_name_version"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    mlflow_model_uri: Mapped[str] = mapped_column(String(2048), nullable=False)
    version: Mapped[str] = mapped_column(String(80), nullable=False)
    source_run_id: Mapped[str | None] = mapped_column(String(255))
    dataset_version_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("dataset_versions.id"))
    metrics_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    status: Mapped[str] = mapped_column(String(60), nullable=False)
    submitted_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/integration.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class IntegrationResource(Base):
    __tablename__ = "integration_resources"
    __table_args__ = (
        UniqueConstraint("project_id", "system", "resource_type", name="uq_integration_resource"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"))
    system: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(80), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(512), nullable=False)
    resource_url: Mapped[str | None] = mapped_column(String(2048))
    metadata_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

Create `aiflow-portal/app/models/audit_event.py`:

```python
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class AuditEvent(Base):
    __tablename__ = "audit_events"
    __table_args__ = (
        Index("ix_audit_events_event_time", "event_time"),
        Index("ix_audit_events_actor_time", "actor_username", "event_time"),
        Index("ix_audit_events_project_time", "project_id", "event_time"),
        Index("ix_audit_events_action_time", "action", "event_time"),
        Index("ix_audit_events_resource", "resource_type", "resource_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    event_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    actor_username: Mapped[str] = mapped_column(String(320), nullable=False)
    tenant_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("tenants.id"))
    project_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"))
    action: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(512), nullable=False)
    source_ip: Mapped[str | None] = mapped_column(INET)
    vpn_user: Mapped[str | None] = mapped_column(String(320))
    device_id: Mapped[str | None] = mapped_column(String(255))
    result: Mapped[str] = mapped_column(String(40), nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
```

- [ ] **Step 5: Register models**

Update `aiflow-portal/app/models/__init__.py`:

```python
from app.models.audit_event import AuditEvent
from app.models.dataset import Dataset, DatasetVersion
from app.models.integration import IntegrationResource
from app.models.model_registry import RegisteredModel
from app.models.project import Project, ProjectMembership
from app.models.runtime import RuntimeEnvironment
from app.models.tenant import Tenant
from app.models.training_job import TrainingJob
from app.models.upload_session import UploadSession
from app.models.user import User

__all__ = [
    "AuditEvent",
    "Dataset",
    "DatasetVersion",
    "IntegrationResource",
    "Project",
    "ProjectMembership",
    "RegisteredModel",
    "RuntimeEnvironment",
    "Tenant",
    "TrainingJob",
    "UploadSession",
    "User",
]
```

- [ ] **Step 6: Update Alembic env imports**

Add this import to `aiflow-portal/alembic/env.py` before `target_metadata = Base.metadata`:

```python
import app.models  # noqa: F401
```

- [ ] **Step 7: Create migration**

Run:

```bash
cd aiflow-portal
uv run alembic revision --autogenerate -m "create core portal tables"
```

Expected: a new file appears in `alembic/versions/` creating all model tables.

- [ ] **Step 8: Run metadata test**

Run:

```bash
uv run pytest tests/test_model_metadata.py -v
```

Expected:

```text
tests/test_model_metadata.py::test_expected_tables_are_registered PASSED
```

- [ ] **Step 9: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add core portal data model"
```

---

### Task 4: Add Authentication Context and RBAC Helpers

**Files:**
- Create: `aiflow-portal/app/core/security.py`
- Create: `aiflow-portal/app/core/permissions.py`
- Create: `aiflow-portal/app/api/deps.py`
- Create: `aiflow-portal/tests/test_permissions.py`

- [ ] **Step 1: Write permission tests**

Create `aiflow-portal/tests/test_permissions.py`:

```python
import pytest

from app.core.permissions import PermissionDenied, require_project_role
from app.core.security import CurrentUser


def test_require_project_role_allows_matching_role():
    user = CurrentUser(
        username="alice@example.com",
        email="alice@example.com",
        groups=["/tenants/dept-a/projects/invoice-ocr/researchers"],
    )

    require_project_role(user, tenant_slug="dept-a", project_slug="invoice-ocr", roles={"researchers"})


def test_require_project_role_denies_missing_role():
    user = CurrentUser(
        username="bob@example.com",
        email="bob@example.com",
        groups=["/tenants/dept-a/projects/invoice-ocr/annotators"],
    )

    with pytest.raises(PermissionDenied):
        require_project_role(
            user,
            tenant_slug="dept-a",
            project_slug="invoice-ocr",
            roles={"researchers"},
        )
```

- [ ] **Step 2: Implement current user model**

Create `aiflow-portal/app/core/security.py`:

```python
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    username: str
    email: str | None = None
    groups: list[str] = []


def decode_dev_token(token: str) -> CurrentUser:
    if token == "dev-platform-admin":
        return CurrentUser(
            username="admin@example.com",
            email="admin@example.com",
            groups=["/platform/admins"],
        )
    if token == "dev-researcher":
        return CurrentUser(
            username="researcher@example.com",
            email="researcher@example.com",
            groups=["/tenants/dept-a/projects/invoice-ocr/researchers"],
        )
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid development token")


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    return decode_dev_token(credentials.credentials)
```

This development-token implementation is temporary and must be replaced with Keycloak JWT validation in Task 5.

- [ ] **Step 3: Implement RBAC helper**

Create `aiflow-portal/app/core/permissions.py`:

```python
from app.core.security import CurrentUser


class PermissionDenied(Exception):
    pass


def is_platform_admin(user: CurrentUser) -> bool:
    return "/platform/admins" in user.groups


def project_group(tenant_slug: str, project_slug: str, role: str) -> str:
    return f"/tenants/{tenant_slug}/projects/{project_slug}/{role}"


def require_platform_admin(user: CurrentUser) -> None:
    if not is_platform_admin(user):
        raise PermissionDenied("platform administrator role is required")


def require_project_role(
    user: CurrentUser,
    *,
    tenant_slug: str,
    project_slug: str,
    roles: set[str],
) -> None:
    if is_platform_admin(user):
        return

    allowed_groups = {project_group(tenant_slug, project_slug, role) for role in roles}
    if allowed_groups.isdisjoint(set(user.groups)):
        raise PermissionDenied("project role is required")
```

- [ ] **Step 4: Add API dependencies**

Create `aiflow-portal/app/api/deps.py`:

```python
from typing import Annotated

from fastapi import Depends, HTTPException, status

from app.core.permissions import PermissionDenied
from app.core.security import CurrentUser, get_current_user

CurrentUserDep = Annotated[CurrentUser, Depends(get_current_user)]


def permission_error_to_http(error: PermissionDenied) -> HTTPException:
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error))
```

- [ ] **Step 5: Run permission tests**

Run:

```bash
uv run pytest tests/test_permissions.py -v
```

Expected: both tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add auth context and rbac helpers"
```

---

### Task 5: Replace Development Auth With Keycloak JWT Validation

**Files:**
- Modify: `aiflow-portal/app/core/security.py`
- Create: `aiflow-portal/app/services/keycloak.py`
- Create: `aiflow-portal/tests/test_security_keycloak.py`

- [ ] **Step 1: Write JWT claims parsing test**

Create `aiflow-portal/tests/test_security_keycloak.py`:

```python
from app.core.security import user_from_claims


def test_user_from_claims_extracts_username_email_and_groups():
    claims = {
        "preferred_username": "alice",
        "email": "alice@example.com",
        "groups": ["/tenants/dept-a/projects/invoice-ocr/researchers"],
    }

    user = user_from_claims(claims)

    assert user.username == "alice"
    assert user.email == "alice@example.com"
    assert user.groups == ["/tenants/dept-a/projects/invoice-ocr/researchers"]
```

- [ ] **Step 2: Add Keycloak JWKS service**

Create `aiflow-portal/app/services/keycloak.py`:

```python
import httpx


class KeycloakClient:
    def __init__(self, issuer_url: str) -> None:
        self.issuer_url = issuer_url.rstrip("/")

    def openid_configuration_url(self) -> str:
        return f"{self.issuer_url}/.well-known/openid-configuration"

    async def get_jwks_uri(self) -> str:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.get(self.openid_configuration_url())
            response.raise_for_status()
            return response.json()["jwks_uri"]
```

- [ ] **Step 3: Add claims parser**

Modify `aiflow-portal/app/core/security.py`:

```python
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from pydantic import BaseModel

from app.core.config import get_settings

bearer_scheme = HTTPBearer(auto_error=False)


class CurrentUser(BaseModel):
    username: str
    email: str | None = None
    groups: list[str] = []


def user_from_claims(claims: dict[str, Any]) -> CurrentUser:
    username = claims.get("preferred_username") or claims.get("sub")
    if not username:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token has no username")

    groups = claims.get("groups") or []
    if not isinstance(groups, list):
        groups = []

    return CurrentUser(
        username=username,
        email=claims.get("email"),
        groups=[str(group) for group in groups],
    )


def decode_unverified_for_mvp(token: str) -> dict[str, Any]:
    return jwt.get_unverified_claims(token)


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> CurrentUser:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")

    settings = get_settings()
    try:
        claims = decode_unverified_for_mvp(credentials.credentials)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    audience = claims.get("aud")
    if settings.app_env != "test" and audience != settings.keycloak_audience:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token audience")

    return user_from_claims(claims)
```

This MVP parser extracts claims but does not yet verify signatures. Before production, replace `decode_unverified_for_mvp` with JWKS-backed signature verification and issuer validation.

- [ ] **Step 4: Run auth tests**

Run:

```bash
uv run pytest tests/test_security_keycloak.py tests/test_permissions.py -v
```

Expected: all tests pass.

- [ ] **Step 5: Commit**

```bash
git add aiflow-portal
git commit -m "feat: parse keycloak user claims"
```

---

### Task 6: Add Audit Event Service and API

**Files:**
- Create: `aiflow-portal/app/schemas/__init__.py`
- Create: `aiflow-portal/app/schemas/audit_event.py`
- Create: `aiflow-portal/app/services/__init__.py`
- Create: `aiflow-portal/app/services/audit_events.py`
- Create: `aiflow-portal/app/core/audit.py`
- Create: `aiflow-portal/app/api/routes/audit_events.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_audit_events.py`

- [ ] **Step 1: Write audit service test**

Create `aiflow-portal/tests/test_audit_events.py`:

```python
from datetime import UTC, datetime

from app.services.audit_events import build_audit_event


def test_build_audit_event_sets_required_fields():
    event = build_audit_event(
        actor_username="alice@example.com",
        action="dataset.create",
        resource_type="dataset",
        resource_id="dataset-1",
        result="success",
        metadata={"name": "raw-invoices"},
    )

    assert event.actor_username == "alice@example.com"
    assert event.action == "dataset.create"
    assert event.resource_type == "dataset"
    assert event.resource_id == "dataset-1"
    assert event.result == "success"
    assert event.metadata_json == {"name": "raw-invoices"}
    assert isinstance(event.event_time, datetime)
    assert event.event_time.tzinfo == UTC
```

- [ ] **Step 2: Implement audit schemas**

Create `aiflow-portal/app/schemas/audit_event.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AuditEventRead(BaseModel):
    id: UUID
    event_time: datetime
    actor_username: str
    tenant_id: UUID | None
    project_id: UUID | None
    action: str
    resource_type: str
    resource_id: str
    source_ip: str | None
    vpn_user: str | None
    device_id: str | None
    result: str
    metadata_json: dict

    model_config = ConfigDict(from_attributes=True)
```

Create empty package files:

```python
# app/schemas/__init__.py
```

```python
# app/services/__init__.py
```

- [ ] **Step 3: Implement audit service**

Create `aiflow-portal/app/services/audit_events.py`:

```python
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent


def build_audit_event(
    *,
    actor_username: str,
    action: str,
    resource_type: str,
    resource_id: str,
    result: str,
    tenant_id: UUID | None = None,
    project_id: UUID | None = None,
    source_ip: str | None = None,
    vpn_user: str | None = None,
    device_id: str | None = None,
    metadata: dict | None = None,
) -> AuditEvent:
    now = datetime.now(UTC)
    return AuditEvent(
        event_time=now,
        actor_username=actor_username,
        tenant_id=tenant_id,
        project_id=project_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        source_ip=source_ip,
        vpn_user=vpn_user,
        device_id=device_id,
        result=result,
        metadata_json=metadata or {},
        created_at=now,
    )


def record_audit_event(db: Session, event: AuditEvent) -> AuditEvent:
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def list_audit_events(db: Session, limit: int = 100) -> list[AuditEvent]:
    statement = select(AuditEvent).order_by(AuditEvent.event_time.desc()).limit(limit)
    return list(db.scalars(statement))
```

Create `aiflow-portal/app/core/audit.py`:

```python
from sqlalchemy.orm import Session

from app.core.security import CurrentUser
from app.models.audit_event import AuditEvent
from app.services.audit_events import build_audit_event, record_audit_event


def audit_success(
    db: Session,
    user: CurrentUser,
    *,
    action: str,
    resource_type: str,
    resource_id: str,
    metadata: dict | None = None,
) -> AuditEvent:
    event = build_audit_event(
        actor_username=user.username,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        result="success",
        metadata=metadata,
    )
    return record_audit_event(db, event)
```

- [ ] **Step 4: Add audit API route**

Create `aiflow-portal/app/api/routes/audit_events.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.database import get_db
from app.schemas.audit_event import AuditEventRead
from app.services.audit_events import list_audit_events

router = APIRouter(prefix="/audit-events", tags=["audit-events"])


@router.get("", response_model=list[AuditEventRead])
def search_audit_events(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = 100,
) -> list:
    _ = user
    return list_audit_events(db, limit=limit)
```

Update `aiflow-portal/app/api/router.py`:

```python
from fastapi import APIRouter

from app.api.routes import audit_events, health

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
```

- [ ] **Step 5: Run audit tests**

Run:

```bash
uv run pytest tests/test_audit_events.py -v
```

Expected: audit test passes.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add audit event service"
```

---

### Task 7: Add Tenant and Project APIs

**Files:**
- Create: `aiflow-portal/app/schemas/tenant.py`
- Create: `aiflow-portal/app/schemas/project.py`
- Create: `aiflow-portal/app/services/tenants.py`
- Create: `aiflow-portal/app/services/projects.py`
- Create: `aiflow-portal/app/api/routes/tenants.py`
- Create: `aiflow-portal/app/api/routes/projects.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_tenants_projects.py`

- [ ] **Step 1: Write service tests**

Create `aiflow-portal/tests/test_tenants_projects.py`:

```python
from app.services.projects import build_project_s3_prefix


def test_build_project_s3_prefix_uses_tenant_and_project_slug():
    prefix = build_project_s3_prefix("department-a", "invoice-ocr")

    assert prefix == "tenants/department-a/projects/invoice-ocr/"
```

- [ ] **Step 2: Add schemas**

Create `aiflow-portal/app/schemas/tenant.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TenantCreate(BaseModel):
    name: str
    slug: str
    description: str | None = None


class TenantRead(BaseModel):
    id: UUID
    name: str
    slug: str
    description: str | None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

Create `aiflow-portal/app/schemas/project.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ProjectCreate(BaseModel):
    tenant_id: UUID
    tenant_slug: str
    name: str
    slug: str
    description: str | None = None


class ProjectRead(BaseModel):
    id: UUID
    tenant_id: UUID
    name: str
    slug: str
    description: str | None
    status: str
    s3_prefix: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

- [ ] **Step 3: Add services**

Create `aiflow-portal/app/services/tenants.py`:

```python
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.schemas.tenant import TenantCreate


def create_tenant(db: Session, payload: TenantCreate, created_by=None) -> Tenant:
    now = datetime.now(UTC)
    tenant = Tenant(
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        status="active",
        created_by=created_by,
        created_at=now,
        updated_at=now,
    )
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant
```

Create `aiflow-portal/app/services/projects.py`:

```python
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.project import Project
from app.schemas.project import ProjectCreate


def build_project_s3_prefix(tenant_slug: str, project_slug: str) -> str:
    return f"tenants/{tenant_slug}/projects/{project_slug}/"


def create_project(db: Session, payload: ProjectCreate, created_by=None) -> Project:
    now = datetime.now(UTC)
    project = Project(
        tenant_id=payload.tenant_id,
        name=payload.name,
        slug=payload.slug,
        description=payload.description,
        status="active",
        s3_prefix=build_project_s3_prefix(payload.tenant_slug, payload.slug),
        created_by=created_by,
        created_at=now,
        updated_at=now,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project
```

- [ ] **Step 4: Add routes**

Create `aiflow-portal/app/api/routes/tenants.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.tenant import TenantCreate, TenantRead
from app.services.tenants import create_tenant

router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("", response_model=TenantRead)
def create_tenant_route(
    payload: TenantCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    tenant = create_tenant(db, payload)
    audit_success(
        db,
        user,
        action="tenant.create",
        resource_type="tenant",
        resource_id=str(tenant.id),
        metadata={"slug": tenant.slug},
    )
    return tenant
```

Create `aiflow-portal/app/api/routes/projects.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.project import ProjectCreate, ProjectRead
from app.services.projects import create_project

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("", response_model=ProjectRead)
def create_project_route(
    payload: ProjectCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    project = create_project(db, payload)
    audit_success(
        db,
        user,
        action="project.create",
        resource_type="project",
        resource_id=str(project.id),
        metadata={"slug": project.slug, "s3_prefix": project.s3_prefix},
    )
    return project
```

Update `aiflow-portal/app/api/router.py`:

```python
from fastapi import APIRouter

from app.api.routes import audit_events, health, projects, tenants

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
api_router.include_router(tenants.router)
api_router.include_router(projects.router)
```

- [ ] **Step 5: Run tests**

Run:

```bash
uv run pytest tests/test_tenants_projects.py -v
```

Expected: project prefix test passes.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add tenant and project APIs"
```

---

### Task 8: Add Dataset Versions and Remote Upload Sessions

**Files:**
- Create: `aiflow-portal/app/schemas/dataset.py`
- Create: `aiflow-portal/app/schemas/upload_session.py`
- Create: `aiflow-portal/app/services/s3_client.py`
- Create: `aiflow-portal/app/services/datasets.py`
- Create: `aiflow-portal/app/services/upload_sessions.py`
- Create: `aiflow-portal/app/api/routes/datasets.py`
- Create: `aiflow-portal/app/api/routes/upload_sessions.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_datasets_upload_sessions.py`

- [ ] **Step 1: Write upload target test**

Create `aiflow-portal/tests/test_datasets_upload_sessions.py`:

```python
from app.services.upload_sessions import build_upload_target_prefix


def test_build_upload_target_prefix_scopes_to_dataset_version():
    prefix = build_upload_target_prefix(
        project_s3_prefix="tenants/dept-a/projects/invoice-ocr/",
        dataset_name="raw-invoices",
        version="v1",
        data_class="raw",
    )

    assert prefix == "tenants/dept-a/projects/invoice-ocr/raw/raw-invoices/v1/"
```

- [ ] **Step 2: Add dataset schemas**

Create `aiflow-portal/app/schemas/dataset.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DatasetCreate(BaseModel):
    project_id: UUID
    name: str
    description: str | None = None
    sensitivity_level: str
    owner_id: UUID


class DatasetVersionCreate(BaseModel):
    dataset_id: UUID
    version: str
    data_class: str
    storage_uri: str
    created_by: UUID


class DatasetRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    description: str | None
    sensitivity_level: str
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

Create `aiflow-portal/app/schemas/upload_session.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class UploadSessionCreate(BaseModel):
    dataset_version_id: UUID
    created_by: UUID
    upload_mode: str
    target_prefix: str
    expected_file_count: int | None = None
    expected_total_bytes: int | None = None


class UploadUrlRequest(BaseModel):
    object_key: str
    content_type: str | None = None


class UploadUrlRead(BaseModel):
    url: str
    fields: dict | None = None
    expires_in: int


class UploadSessionRead(BaseModel):
    id: UUID
    dataset_version_id: UUID
    upload_mode: str
    target_prefix: str
    status: str
    expires_at: datetime
    manifest_json: dict

    model_config = ConfigDict(from_attributes=True)
```

- [ ] **Step 3: Add S3 client wrapper**

Create `aiflow-portal/app/services/s3_client.py`:

```python
import boto3

from app.core.config import get_settings


def get_s3_client():
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint_url,
        region_name=settings.s3_region,
        aws_access_key_id=settings.s3_access_key_id,
        aws_secret_access_key=settings.s3_secret_access_key,
    )


def create_presigned_put_url(object_key: str, content_type: str | None = None, expires_in: int = 3600) -> str:
    settings = get_settings()
    params = {"Bucket": settings.s3_bucket, "Key": object_key}
    if content_type:
        params["ContentType"] = content_type
    return get_s3_client().generate_presigned_url(
        "put_object",
        Params=params,
        ExpiresIn=expires_in,
    )
```

- [ ] **Step 4: Add dataset and upload services**

Create `aiflow-portal/app/services/datasets.py`:

```python
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.dataset import Dataset, DatasetVersion
from app.schemas.dataset import DatasetCreate, DatasetVersionCreate


def create_dataset(db: Session, payload: DatasetCreate) -> Dataset:
    now = datetime.now(UTC)
    dataset = Dataset(
        project_id=payload.project_id,
        name=payload.name,
        description=payload.description,
        sensitivity_level=payload.sensitivity_level,
        owner_id=payload.owner_id,
        created_at=now,
        updated_at=now,
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset


def create_dataset_version(db: Session, payload: DatasetVersionCreate) -> DatasetVersion:
    now = datetime.now(UTC)
    version = DatasetVersion(
        dataset_id=payload.dataset_id,
        version=payload.version,
        data_class=payload.data_class,
        storage_uri=payload.storage_uri,
        status="draft",
        created_by=payload.created_by,
        created_at=now,
    )
    db.add(version)
    db.commit()
    db.refresh(version)
    return version
```

Create `aiflow-portal/app/services/upload_sessions.py`:

```python
from datetime import UTC, datetime, timedelta

from sqlalchemy.orm import Session

from app.models.upload_session import UploadSession
from app.schemas.upload_session import UploadSessionCreate


def build_upload_target_prefix(
    *,
    project_s3_prefix: str,
    dataset_name: str,
    version: str,
    data_class: str,
) -> str:
    return f"{project_s3_prefix}{data_class}/{dataset_name}/{version}/"


def create_upload_session(db: Session, payload: UploadSessionCreate) -> UploadSession:
    now = datetime.now(UTC)
    session = UploadSession(
        dataset_version_id=payload.dataset_version_id,
        created_by=payload.created_by,
        upload_mode=payload.upload_mode,
        target_prefix=payload.target_prefix,
        status="open",
        expires_at=now + timedelta(hours=24),
        expected_file_count=payload.expected_file_count,
        expected_total_bytes=payload.expected_total_bytes,
        manifest_json={},
        created_at=now,
        updated_at=now,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session
```

- [ ] **Step 5: Add dataset and upload routes**

Create `aiflow-portal/app/api/routes/datasets.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.dataset import DatasetCreate, DatasetRead
from app.services.datasets import create_dataset

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.post("", response_model=DatasetRead)
def create_dataset_route(
    payload: DatasetCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    dataset = create_dataset(db, payload)
    audit_success(
        db,
        user,
        action="dataset.create",
        resource_type="dataset",
        resource_id=str(dataset.id),
        metadata={"name": dataset.name},
    )
    return dataset
```

Create `aiflow-portal/app/api/routes/upload_sessions.py`:

```python
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.upload_session import UploadSessionCreate, UploadSessionRead, UploadUrlRead, UploadUrlRequest
from app.services.s3_client import create_presigned_put_url
from app.services.upload_sessions import create_upload_session

router = APIRouter(prefix="/upload-sessions", tags=["upload-sessions"])


@router.post("", response_model=UploadSessionRead)
def create_upload_session_route(
    payload: UploadSessionCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    session = create_upload_session(db, payload)
    audit_success(
        db,
        user,
        action="dataset.upload_url.create",
        resource_type="upload_session",
        resource_id=str(session.id),
        metadata={"target_prefix": session.target_prefix, "upload_mode": session.upload_mode},
    )
    return session


@router.post("/{session_id}/presigned-put", response_model=UploadUrlRead)
def create_upload_url_route(
    session_id: UUID,
    payload: UploadUrlRequest,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    _ = session_id
    url = create_presigned_put_url(payload.object_key, payload.content_type)
    audit_success(
        db,
        user,
        action="dataset.upload_url.create",
        resource_type="s3_object",
        resource_id=payload.object_key,
        metadata={"content_type": payload.content_type},
    )
    return UploadUrlRead(url=url, fields=None, expires_in=3600)
```

Update `aiflow-portal/app/api/router.py`:

```python
from fastapi import APIRouter

from app.api.routes import audit_events, datasets, health, projects, tenants, upload_sessions

api_router = APIRouter(prefix="/api")
api_router.include_router(health.router)
api_router.include_router(audit_events.router)
api_router.include_router(tenants.router)
api_router.include_router(projects.router)
api_router.include_router(datasets.router)
api_router.include_router(upload_sessions.router)
```

- [ ] **Step 6: Run upload tests**

Run:

```bash
uv run pytest tests/test_datasets_upload_sessions.py -v
```

Expected: upload target prefix test passes.

- [ ] **Step 7: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add datasets and upload sessions"
```

---

### Task 9: Add Runtime Environments and Training Job APIs

**Files:**
- Create: `aiflow-portal/app/schemas/runtime.py`
- Create: `aiflow-portal/app/schemas/training_job.py`
- Create: `aiflow-portal/app/services/runtimes.py`
- Create: `aiflow-portal/app/services/training_jobs.py`
- Create: `aiflow-portal/app/api/routes/runtimes.py`
- Create: `aiflow-portal/app/api/routes/training_jobs.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_runtimes_training_jobs.py`

- [ ] **Step 1: Write network profile test**

Create `aiflow-portal/tests/test_runtimes_training_jobs.py`:

```python
import pytest

from app.services.training_jobs import validate_network_profile


def test_validate_network_profile_accepts_supported_profiles():
    for profile in ["offline", "mirror-only", "proxy-approved", "admin-debug"]:
        validate_network_profile(profile)


def test_validate_network_profile_rejects_unknown_profile():
    with pytest.raises(ValueError):
        validate_network_profile("free-internet")
```

- [ ] **Step 2: Add runtime and job schemas**

Create `aiflow-portal/app/schemas/runtime.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class RuntimeEnvironmentCreate(BaseModel):
    name: str
    description: str | None = None
    image_digest: str
    cuda_version: str | None = None
    python_version: str | None = None
    pytorch_version: str | None = None
    tensorflow_version: str | None = None
    base_os: str | None = None
    created_by: UUID


class RuntimeEnvironmentRead(BaseModel):
    id: UUID
    name: str
    image_digest: str
    cuda_version: str | None
    python_version: str | None
    pytorch_version: str | None
    tensorflow_version: str | None
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

Create `aiflow-portal/app/schemas/training_job.py`:

```python
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TrainingJobCreate(BaseModel):
    project_id: UUID
    name: str
    submitted_by: UUID
    git_repo: str
    git_commit: str
    image_digest: str
    dataset_version_id: UUID | None = None
    runtime_environment_id: UUID | None = None
    network_profile: str = "offline"
    command: str
    parameters_json: dict = {}
    gpu_count: int = 1
    cpu_limit: str | None = None
    memory_limit: str | None = None


class TrainingJobRead(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    git_repo: str
    git_commit: str
    image_digest: str
    network_profile: str
    command: str
    status: str
    mlflow_run_id: str | None
    log_url: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
```

- [ ] **Step 3: Add runtime and job services**

Create `aiflow-portal/app/services/runtimes.py`:

```python
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.runtime import RuntimeEnvironment
from app.schemas.runtime import RuntimeEnvironmentCreate


def create_runtime_environment(db: Session, payload: RuntimeEnvironmentCreate) -> RuntimeEnvironment:
    runtime = RuntimeEnvironment(
        name=payload.name,
        description=payload.description,
        image_digest=payload.image_digest,
        cuda_version=payload.cuda_version,
        python_version=payload.python_version,
        pytorch_version=payload.pytorch_version,
        tensorflow_version=payload.tensorflow_version,
        base_os=payload.base_os,
        status="active",
        created_by=payload.created_by,
        created_at=datetime.now(UTC),
    )
    db.add(runtime)
    db.commit()
    db.refresh(runtime)
    return runtime
```

Create `aiflow-portal/app/services/training_jobs.py`:

```python
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.training_job import TrainingJob
from app.schemas.training_job import TrainingJobCreate

SUPPORTED_NETWORK_PROFILES = {"offline", "mirror-only", "proxy-approved", "admin-debug"}


def validate_network_profile(network_profile: str) -> None:
    if network_profile not in SUPPORTED_NETWORK_PROFILES:
        raise ValueError(f"unsupported network profile: {network_profile}")


def create_training_job(db: Session, payload: TrainingJobCreate) -> TrainingJob:
    validate_network_profile(payload.network_profile)
    now = datetime.now(UTC)
    job = TrainingJob(
        project_id=payload.project_id,
        name=payload.name,
        submitted_by=payload.submitted_by,
        git_repo=payload.git_repo,
        git_commit=payload.git_commit,
        image_digest=payload.image_digest,
        dataset_version_id=payload.dataset_version_id,
        runtime_environment_id=payload.runtime_environment_id,
        network_profile=payload.network_profile,
        command=payload.command,
        parameters_json=payload.parameters_json,
        gpu_count=payload.gpu_count,
        cpu_limit=payload.cpu_limit,
        memory_limit=payload.memory_limit,
        status="queued",
        created_at=now,
        updated_at=now,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    return job
```

- [ ] **Step 4: Add runtime and training job routes**

Create `aiflow-portal/app/api/routes/runtimes.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.runtime import RuntimeEnvironmentCreate, RuntimeEnvironmentRead
from app.services.runtimes import create_runtime_environment

router = APIRouter(prefix="/runtime-environments", tags=["runtime-environments"])


@router.post("", response_model=RuntimeEnvironmentRead)
def create_runtime_route(
    payload: RuntimeEnvironmentCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    runtime = create_runtime_environment(db, payload)
    audit_success(
        db,
        user,
        action="runtime.create",
        resource_type="runtime_environment",
        resource_id=str(runtime.id),
        metadata={"image_digest": runtime.image_digest},
    )
    return runtime
```

Create `aiflow-portal/app/api/routes/training_jobs.py`:

```python
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.training_job import TrainingJobCreate, TrainingJobRead
from app.services.training_jobs import create_training_job

router = APIRouter(prefix="/training-jobs", tags=["training-jobs"])


@router.post("", response_model=TrainingJobRead)
def create_training_job_route(
    payload: TrainingJobCreate,
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
):
    try:
        job = create_training_job(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    audit_success(
        db,
        user,
        action="job.submit",
        resource_type="training_job",
        resource_id=str(job.id),
        metadata={
            "git_commit": job.git_commit,
            "image_digest": job.image_digest,
            "network_profile": job.network_profile,
        },
    )
    return job
```

Update `aiflow-portal/app/api/router.py`:

```python
from fastapi import APIRouter

from app.api.routes import (
    audit_events,
    datasets,
    health,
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
api_router.include_router(datasets.router)
api_router.include_router(upload_sessions.router)
api_router.include_router(runtimes.router)
api_router.include_router(training_jobs.router)
```

- [ ] **Step 5: Run runtime/job tests**

Run:

```bash
uv run pytest tests/test_runtimes_training_jobs.py -v
```

Expected: network profile tests pass.

- [ ] **Step 6: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add runtimes and training job APIs"
```

---

### Task 10: Add Integration Health Checks

**Files:**
- Create: `aiflow-portal/app/schemas/integration.py`
- Create: `aiflow-portal/app/services/integrations.py`
- Create: `aiflow-portal/app/api/routes/integrations.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_integrations.py`

- [ ] **Step 1: Write integration status test**

Create `aiflow-portal/tests/test_integrations.py`:

```python
from app.services.integrations import build_integration_status


def test_build_integration_status_defaults_to_unknown():
    status = build_integration_status("gitea", None)

    assert status == {
        "system": "gitea",
        "status": "unknown",
        "url": None,
    }
```

- [ ] **Step 2: Add schema and service**

Create `aiflow-portal/app/schemas/integration.py`:

```python
from pydantic import BaseModel


class IntegrationStatus(BaseModel):
    system: str
    status: str
    url: str | None
```

Create `aiflow-portal/app/services/integrations.py`:

```python
def build_integration_status(system: str, url: str | None) -> dict[str, str | None]:
    return {"system": system, "status": "unknown", "url": url}


def list_integration_statuses() -> list[dict[str, str | None]]:
    systems = [
        ("gitea", None),
        ("rustfs", None),
        ("mlflow", None),
        ("label-studio", None),
        ("harbor", None),
        ("jupyterhub", None),
        ("loki", None),
        ("prometheus", None),
    ]
    return [build_integration_status(system, url) for system, url in systems]
```

- [ ] **Step 3: Add integration route**

Create `aiflow-portal/app/api/routes/integrations.py`:

```python
from fastapi import APIRouter

from app.api.deps import CurrentUserDep
from app.schemas.integration import IntegrationStatus
from app.services.integrations import list_integration_statuses

router = APIRouter(prefix="/integrations", tags=["integrations"])


@router.get("/health", response_model=list[IntegrationStatus])
def integration_health(user: CurrentUserDep):
    _ = user
    return list_integration_statuses()
```

Update `aiflow-portal/app/api/router.py` to include:

```python
from app.api.routes import integrations

api_router.include_router(integrations.router)
```

- [ ] **Step 4: Run integration tests**

Run:

```bash
uv run pytest tests/test_integrations.py -v
```

Expected: integration status test passes.

- [ ] **Step 5: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add integration health endpoint"
```

---

### Task 11: Add Minimal CLI Upload Design Stub

**Files:**
- Create: `aiflow-portal/app/cli/__init__.py`
- Create: `aiflow-portal/app/cli/upload.py`
- Create: `aiflow-portal/tests/test_cli_upload_manifest.py`

- [ ] **Step 1: Write manifest test**

Create `aiflow-portal/tests/test_cli_upload_manifest.py`:

```python
from pathlib import Path

from app.cli.upload import build_manifest


def test_build_manifest_records_file_size(tmp_path: Path):
    sample = tmp_path / "sample.txt"
    sample.write_text("hello", encoding="utf-8")

    manifest = build_manifest(tmp_path)

    assert manifest == [
        {
            "path": "sample.txt",
            "size": 5,
        }
    ]
```

- [ ] **Step 2: Add CLI manifest builder**

Create `aiflow-portal/app/cli/__init__.py`:

```python
# CLI helpers for AIFlow Portal.
```

Create `aiflow-portal/app/cli/upload.py`:

```python
from pathlib import Path


def build_manifest(root: Path) -> list[dict[str, int | str]]:
    files: list[dict[str, int | str]] = []
    for path in sorted(root.rglob("*")):
        if path.is_file():
            files.append(
                {
                    "path": str(path.relative_to(root)).replace("\\", "/"),
                    "size": path.stat().st_size,
                }
            )
    return files
```

- [ ] **Step 3: Run CLI manifest test**

Run:

```bash
uv run pytest tests/test_cli_upload_manifest.py -v
```

Expected: manifest test passes.

- [ ] **Step 4: Commit**

```bash
git add aiflow-portal
git commit -m "feat: add upload cli manifest helper"
```

---

### Task 12: End-to-End Local Verification

**Files:**
- Modify: `aiflow-portal/README.md`
- Create: `aiflow-portal/docs/local-verification.md`

- [ ] **Step 1: Add local verification guide**

Create `aiflow-portal/docs/local-verification.md`:

```markdown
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
```

- [ ] **Step 2: Update README**

Append to `aiflow-portal/README.md`:

```markdown
## Verification

See `docs/local-verification.md`.
```

- [ ] **Step 3: Run full test suite**

Run:

```bash
cd aiflow-portal
uv run pytest -v
```

Expected: all tests pass.

- [ ] **Step 4: Run lint**

Run:

```bash
uv run ruff check app tests
```

Expected: no lint errors.

- [ ] **Step 5: Commit**

```bash
git add aiflow-portal
git commit -m "docs: add local verification guide"
```

---

## Plan Self-Review

Spec coverage:

- Tenant and project management: Tasks 3 and 7.
- Project-scoped RBAC: Task 4.
- Keycloak OIDC claim extraction: Task 5.
- Audit events: Task 6.
- Dataset metadata and upload sessions: Task 8.
- Remote data transfer with presigned S3 upload: Task 8.
- Training runtime and network profile metadata: Task 9.
- Training job submission skeleton: Task 9.
- Integration health page/API: Task 10.
- CLI upload manifest foundation: Task 11.
- Local verification: Task 12.

Deferred but intentionally not missing from MVP:

- Production-grade JWKS signature verification is noted in Task 5 and must be completed before production exposure.
- Actual Docker/Ray runner execution is deferred after metadata and API skeleton.
- Multipart upload completion and checksum verification are deferred to the next implementation plan after basic upload sessions.
- React/Next.js UI is deferred; this plan builds backend API first.

