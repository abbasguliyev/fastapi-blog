from pydantic import BaseModel
from typing import Any, TypeVar, Generic

T = TypeVar("T")

class PaginationFilter(BaseModel):
    limit: int = 10
    last_id: int = 0

class PaginatedResponse(BaseModel, Generic[T]):
    data: list[T]
    next_cursor: int | None