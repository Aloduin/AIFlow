# AIFlow Portal

Thin management portal for the AIFlow internal AI platform.

## Local Development

```bash
uv sync --extra dev
uv run pytest
uv run uvicorn app.main:app --reload
```

## Verification

See `docs/local-verification.md`.
