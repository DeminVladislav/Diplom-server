from pydantic import BaseModel, ConfigDict
from typing import List


class AuthorBase(BaseModel):
    name: str
    biography: str | None = None
    image_url: str | None = None


class AuthorCreate(AuthorBase):
    book_ids: List[int] = []


class AuthorUpdate(AuthorBase):
    name: str | None = None
    image_url: str | None = None
    biography: str | None = None


class Author(AuthorBase):
    id: int
    books: List['Book'] = []

    model_config = ConfigDict(from_attributes=True)



