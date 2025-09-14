from pydantic import BaseModel, ConfigDict
from typing import List

from app.schemas.author import Author
from app.schemas.genre import Genre
from app.schemas.review import Review


class BookBase(BaseModel):
    title: str
    description: str | None = None
    publication_year: int | None = None
    image_url: str | None = None
    text_url: str | None = None


class BookCreate(BookBase):
    author_ids: List[int] = []
    genre_ids: List[int] = []
    text_url: str | None = None


class BookUpdate(BookBase):
    title: str | None = None
    description: str | None = None
    publication_year: int | None = None
    image_url: str | None = None
    text_url: str | None = None
    author_ids: List[int] | None = None
    genre_ids: List[int] | None = None


class Book(BookBase):
    id: int
    authors: List['Author'] = []
    genres: List['Genre'] = []
    reviews: List['Review'] = []
    model_config = ConfigDict(from_attributes=True)


Book.model_rebuild()
