from pydantic import BaseModel, ConfigDict
from core.schemas import PaginationFilter

class BlogCreate(BaseModel):
    title: str
    content: str

class BlogUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    image: str | None = None

class AuthorInfo(BaseModel):
    first_name: str
    last_name: str

    model_config = ConfigDict(from_attributes=True)


class BlogResponse(BaseModel):
    id: int
    title: str
    content: str
    author: AuthorInfo
    image: str | None

    model_config = ConfigDict(from_attributes=True)


class BlogFilter(PaginationFilter):
    title: str | None = None
    user_id: int | None = None
    