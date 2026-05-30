from pydantic import BaseModel, ConfigDict, EmailStr
from core.schemas import PaginationFilter


class UserRegister(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None

class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    blog_count: int

    model_config = ConfigDict(from_attributes=True)

class UserRegisterResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)

class UserFilter(PaginationFilter):
    full_name: str | None = None
    email: str | None = None
    is_active: bool | None = None