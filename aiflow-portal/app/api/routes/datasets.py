from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import CurrentUserDep
from app.core.audit import audit_success
from app.core.database import get_db
from app.schemas.common import Page
from app.schemas.dataset import DatasetCreate, DatasetRead
from app.services.datasets import create_dataset, list_datasets

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("", response_model=Page[DatasetRead])
def list_datasets_route(
    user: CurrentUserDep,
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(100, ge=1, le=500),
):
    _ = user
    items = list_datasets(db, limit=limit)
    return Page(items=items, limit=limit, count=len(items))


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

