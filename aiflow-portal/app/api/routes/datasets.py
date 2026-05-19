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

