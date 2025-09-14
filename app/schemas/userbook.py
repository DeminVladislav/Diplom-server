from pydantic import BaseModel, ConfigDict
from typing import Optional

from app.schemas.user import User


class UserBookBase(BaseModel):
    title: str
    description: Optional[str] = None
    publication_year: Optional[int] = None
    authors_info: Optional[str] = None
    genres_info: Optional[str] = None
    pdf_url: Optional[str] = None


class UserBookCreate(UserBookBase):
    sender_id: int


class UserBookUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    publication_year: Optional[int] = None
    authors_info: Optional[str] = None
    genres_info: Optional[str] = None
    pdf_url: Optional[str] = None


class UserBook(UserBookBase):
    id: int
    send_by: User

    model_config = ConfigDict(from_attributes=True)