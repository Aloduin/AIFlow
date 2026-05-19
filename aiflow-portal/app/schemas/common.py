from typing import Generic, TypeVar

from pydantic import BaseModel, Field, model_validator

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: list[T]
    limit: int = Field(ge=1, le=500)
    count: int

    @model_validator(mode="before")
    @classmethod
    def default_count(cls, data):
        if isinstance(data, dict) and "count" not in data:
            data = {**data, "count": len(data.get("items", []))}
        return data
