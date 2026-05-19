from datetime import UTC, datetime

from sqlalchemy import select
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


def list_datasets(db: Session, limit: int = 100) -> list[Dataset]:
    statement = select(Dataset).order_by(Dataset.created_at.desc()).limit(limit)
    return list(db.scalars(statement))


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

