# Dataset Transfer Closure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the MVP dataset transfer loop with scoped presigned downloads, manifest validation, RustFS object verification, and audit events.

**Architecture:** Keep FastAPI out of the large-file byte path. The portal validates authorization scope and metadata, RustFS handles bytes through S3-compatible presigned URLs, and PostgreSQL records session state and audit events.

**Tech Stack:** Python 3.11+, uv, FastAPI, SQLAlchemy 2.x, Pydantic v2, boto3, pytest, ruff.

---

## Task 1: S3 Download and Object Metadata Helpers

**Files:**
- Modify: `aiflow-portal/app/services/s3_client.py`
- Modify: `aiflow-portal/tests/test_s3_client.py`

- [ ] **Step 1: Write failing tests**

Add tests for `build_head_object_params` and `create_presigned_get_url`.

- [ ] **Step 2: Run tests**

Run `uv run pytest tests/test_s3_client.py -v`.

- [ ] **Step 3: Implement helpers**

Add `build_object_params`, `create_presigned_get_url`, and `head_object_metadata`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_s3_client.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add s3 download helpers`.

## Task 2: Upload Manifest Validation and Verification Service

**Files:**
- Modify: `aiflow-portal/app/schemas/upload_session.py`
- Modify: `aiflow-portal/app/services/upload_sessions.py`
- Create: `aiflow-portal/tests/test_upload_session_verification.py`

- [ ] **Step 1: Write failing tests**

Test manifest entries are scoped to the upload prefix and size mismatches produce failed verification results.

- [ ] **Step 2: Run tests**

Run `uv run pytest tests/test_upload_session_verification.py -v`.

- [ ] **Step 3: Implement verification helpers**

Add `UploadVerifyRequest`, `UploadVerificationError`, `iter_manifest_files`, `validate_manifest_in_prefix`, and `verify_upload_session_objects`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_upload_session_verification.py tests/test_upload_session_security.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: verify upload session manifests`.

## Task 3: Upload Verification API

**Files:**
- Modify: `aiflow-portal/app/api/routes/upload_sessions.py`
- Create: `aiflow-portal/tests/test_upload_verification_api.py`

- [ ] **Step 1: Write failing route registration test**

Assert `/api/upload-sessions/{session_id}/verify` is registered.

- [ ] **Step 2: Run test**

Run `uv run pytest tests/test_upload_verification_api.py -v`.

- [ ] **Step 3: Implement route**

Add `POST /upload-sessions/{session_id}/verify`, setting `verified` on success and `failed` on verification mismatch. Emit `dataset.upload.verify` and `dataset.upload.fail`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_upload_verification_api.py tests/test_upload_session_verification.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add upload verification api`.

## Task 4: Presigned Download API

**Files:**
- Create: `aiflow-portal/app/schemas/download.py`
- Create: `aiflow-portal/app/api/routes/downloads.py`
- Modify: `aiflow-portal/app/api/router.py`
- Create: `aiflow-portal/tests/test_download_api.py`

- [ ] **Step 1: Write failing route registration test**

Assert `/api/downloads/presigned-get` is registered.

- [ ] **Step 2: Run test**

Run `uv run pytest tests/test_download_api.py -v`.

- [ ] **Step 3: Implement schemas and route**

Add `DownloadUrlRequest`, `DownloadUrlRead`, and `POST /downloads/presigned-get`. Use the same prefix guard as upload sessions and emit `dataset.download_url.create`.

- [ ] **Step 4: Run tests**

Run `uv run pytest tests/test_download_api.py tests/test_s3_client.py -v`.

- [ ] **Step 5: Commit**

Commit as `feat: add presigned download api`.

## Task 5: Docs and Full Verification

**Files:**
- Modify: `aiflow-portal/docs/backend-smoke-test.md`

- [ ] **Step 1: Update smoke docs**

Document upload verification and download URL endpoints.

- [ ] **Step 2: Run full verification**

Run:

```powershell
uv run pytest -v
uv run ruff check app tests
```

- [ ] **Step 3: Commit**

Commit as `docs: document dataset transfer closure`.

## Completion Criteria

- Upload session completion rejects manifest keys outside the session prefix.
- Upload session verification marks sessions `verified` or `failed`.
- Download presigned URLs are scoped by prefix.
- Relevant audit events are emitted.
- `uv run pytest -v` passes.
- `uv run ruff check app tests` passes.
- Branch is pushed to remote.
