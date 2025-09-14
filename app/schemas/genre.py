from pydantic import BaseModel, ConfigDict
from typing import List


class GenreBase(BaseModel):
    name: str
    description: str | None = None


class GenreCreate(GenreBase):
    book_ids: List[int] = []


class GenreUpdate(GenreBase):
    name: str | None = None
    description: str | None = None


class Genre(GenreBase):
    id: int
    books: List['Book'] = []

    model_config = ConfigDict(from_attributes=True)



