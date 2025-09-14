from pydantic import BaseModel, ConfigDict
from typing import List


class UserBase(BaseModel):
    username: str
    email: str
    is_admin: bool | None = False


class UserCreate(UserBase):
    hashed_password: str


class UserUpdate(UserBase):
    username: str | None = None
    email: str | None = None
    is_admin: bool | None = False


class User(UserBase):
    id: int
    favorite_books: List['Book'] = []

    model_config = ConfigDict(from_attributes=True)



