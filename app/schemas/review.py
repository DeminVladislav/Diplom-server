from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional
from .user import User


# Базовая схема для отзыва
class ReviewBase(BaseModel):
    content: str
    rating: int = Field(ge=1, le=5)  # Оценка от 1 до 5


# Схема для создания отзыва
class ReviewCreate(ReviewBase):
    book_id: int


# Схема для обновления отзыва
class ReviewUpdate(BaseModel):
    content: Optional[str] = None
    rating: Optional[int] = Field(None, ge=1, le=5)


# Полная схема для отзыва (включая связанные сущности)
class Review(ReviewBase):
    id: int
    user: User
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


