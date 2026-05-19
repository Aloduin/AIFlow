# Project Membership and Model Management Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add the missing MVP backend capabilities for project role assignments and registered model lifecycle management.

**Architecture:** Keep the portal as the metadata and audit control plane. Project memberships use existing `ProjectMembership` and `User` records. Model management uses the existing `RegisteredModel` table and exposes thin FastAPI CRUD-style lifecycle endpoints with audit events.

**Tech Stack:** Python 3.11+, uv, FastAPI, SQLAlchemy 2.x, Pydantic v2, PostgreSQL, pytest, ruff.

---

## Scope

This phase implements:

- Project membership schemas, services, and API routes.
- Registered model schemas, services, and API routes.
- Model status lifecycle validation.
- Audit records for membership and model mutations.
- Smoke verification docs for the new endpoints.

This phase does not integrate with the live MLflow API. The portal stores MLflow model URIs and run IDs as metadata links.

## Task 1: Project Membership Service

**Files:**
- Create: `aiflow-portal/app/schemas/project_membership.py`
- Create: `aiflow-portal/app/services/project_memberships.py`
- Create: `aiflow-portal/tests/test_project_memberships.py`

- [ ] **Step 1: Write role validation tests**

Create tests for accepted and rejected membership roles.

- [ ] **Step 2: Run tests and verify they fail**

Run `uv run pytest tests/test_project_memberships.py -v`.

- [ ] **Step 3: Implement schemas and service helpers**

Add `ProjectMembershipCreate`, `ProjectMembershipRead`, `SUPPORTED_PROJECT_ROLES`, `validate_project_role`, `create_project_membership`, and `list_project_memberships`.

- [ ] **Step 4: Run membership tests**

Run `uv run pytest tests/test_project_memberships.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add project membership service`.

## Task 2: Project Membership API

**Files:**
- Create: `aiflow-portal/app/api/routes/project_memberships.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_project_membership_api.py`

- [ ] **Step 1: Write route smoke test**

Assert the router exposes `/api/project-memberships`.

- [ ] **Step 2: Run test and verify it fails**

Run `uv run pytest tests/test_project_membership_api.py -v`.

- [ ] **Step 3: Implement routes**

Add `GET /project-memberships` and `POST /project-memberships`, including audit action `project.member.add`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_project_memberships.py tests/test_project_membership_api.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add project membership api`.

## Task 3: Registered Model Service

**Files:**
- Create: `aiflow-portal/app/schemas/model_registry.py`
- Create: `aiflow-portal/app/services/model_registry.py`
- Create: `aiflow-portal/tests/test_model_registry.py`

- [ ] **Step 1: Write model lifecycle tests**

Test valid `development -> candidate -> validated -> production -> archived` transitions and invalid reopen transitions.

- [ ] **Step 2: Run tests and verify they fail**

Run `uv run pytest tests/test_model_registry.py -v`.

- [ ] **Step 3: Implement model schemas and service helpers**

Add model create/read/status schemas, transition validation, create/list/get/update status helpers.

- [ ] **Step 4: Run model registry tests**

Run `uv run pytest tests/test_model_registry.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add registered model service`.

## Task 4: Registered Model API

**Files:**
- Create: `aiflow-portal/app/api/routes/models.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_model_api.py`

- [ ] **Step 1: Write route smoke test**

Assert the router exposes `/api/models`.

- [ ] **Step 2: Run test and verify it fails**

Run `uv run pytest tests/test_model_api.py -v`.

- [ ] **Step 3: Implement routes**

Add `GET /models`, `POST /models`, and `PATCH /models/{model_id}/status`, including audit actions `model.register`, `model.status.update`, `model.approve`, and `model.archive`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_model_registry.py tests/test_model_api.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add registered model api`.

## Task 5: Verification and Docs

**Files:**
- Modify: `aiflow-portal/docs/backend-smoke-test.md`

- [ ] **Step 1: Update smoke docs**

Document the new membership and model endpoints.

- [ ] **Step 2: Run full verification**

Run:

```powershell
uv run pytest -v
uv run ruff check app tests
```

- [ ] **Step 3: Commit**

Commit as `docs: update backend smoke coverage`.

## Completion Criteria

- Project memberships can be created and listed.
- Registered models can be created, listed, and moved through approved lifecycle states.
- Mutation endpoints emit audit events.
- `uv run pytest -v` passes.
- `uv run ruff check app tests` passes.
- Branch is pushed to remote.
