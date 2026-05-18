# AIFlow

AIFlow is a multi-tenant S3-compatible internal AI platform design and implementation project.

Current direction:

- Thin AIFlow Portal control plane.
- Python/FastAPI backend.
- Keycloak unified authentication.
- Headscale/Tailscale remote access.
- Gitea code management.
- RustFS-first S3-compatible storage validation.
- MLflow experiment and model management.
- Harbor image registry.
- Loki logs and PostgreSQL audit tables.

## Development Environment

This repository uses `uv` to manage the Python environment.

```bash
uv sync --group dev
uv run python --version
```

Project documents are under `docs/superpowers/`.

