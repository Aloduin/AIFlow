from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.models.runtime import RuntimeEnvironment
from app.schemas.runtime import RuntimeEnvironmentCreate


def create_runtime_environment(
    db: Session, payload: RuntimeEnvironmentCreate
) -> RuntimeEnvironment:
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

