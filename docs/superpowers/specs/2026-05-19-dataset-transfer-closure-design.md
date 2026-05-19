# Dataset Transfer Closure Design

Date: 2026-05-19

## Purpose

This phase closes the first practical dataset transfer loop for remote teams using VPN plus HTTPS. The portal remains the authorization and audit control plane. RustFS continues to handle object bytes through S3-compatible presigned URLs.

## Scope

In scope:

- Generate scoped presigned download URLs.
- Validate uploaded manifest entries before accepting an upload completion request.
- Verify uploaded objects in RustFS by key and expected size.
- Mark upload sessions `verified` or `failed`.
- Emit audit events for download URL creation, upload verification, and upload verification failure.

Out of scope:

- Full multipart upload orchestration.
- Browser UI.
- FastAPI proxying large file bodies.
- RustFS bucket policy automation.

## Design

Upload sessions already own a `target_prefix`. Every object key in a manifest must normalize to that prefix and must not include parent-directory segments. Completion records the manifest and marks the session `uploaded`, but verification is a separate step so the portal can distinguish "client claims upload finished" from "storage confirms upload exists."

The verification service reads manifest entries shaped as:

```json
{
  "files": [
    {
      "object_key": "tenants/dept/projects/p1/raw/data/v1/file.csv",
      "size": 1234,
      "checksum": "optional-client-provided-value"
    }
  ]
}
```

For this phase, the portal validates object existence and size using S3 `HeadObject`. Checksum comparison is accepted in the manifest but not enforced yet because S3-compatible checksum behavior varies by backend and client upload mode.

Download URLs use S3 `get_object` presigning. The route checks the requested object key against a caller-provided `target_prefix`, then emits `dataset.download_url.create`. The target prefix is explicit in this phase because dataset-version-to-project-prefix lookup is not yet modeled in the service layer.

## API Additions

```text
POST /api/upload-sessions/{session_id}/verify
POST /api/downloads/presigned-get
```

Download request:

```json
{
  "object_key": "tenants/dept/projects/p1/raw/data/v1/file.csv",
  "target_prefix": "tenants/dept/projects/p1/raw/data/v1/"
}
```

Upload verify response reuses `UploadSessionRead`.

## Failure Behavior

- Object key outside prefix: `400`.
- Missing upload session: `404`.
- Verification mismatch: session becomes `failed`; route returns `400` with mismatch details.
- Successful verification: session becomes `verified`.

## Testing

Unit tests cover:

- Manifest prefix validation.
- Verification result calculation with fake S3 metadata.
- Presigned GET route registration.
- S3 helper key normalization and presigned operation name.

Full verification remains:

```powershell
uv run pytest -v
uv run ruff check app tests
```
