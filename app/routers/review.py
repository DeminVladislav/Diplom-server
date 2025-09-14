from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.schemas.review import ReviewCreate, ReviewUpdate, Review
from app.crud.review import create_review, get_review, get_reviews_for_book, update_review, delete_review
from app.utils import get_current_user
from app.schemas.user import User

router = APIRouter()


# Создание отзыва
@router.post("/reviews/", response_model=Review)
async def create_new_review(
        review: ReviewCreate,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    return await create_review(session, review, current_user.id)


# Получение отзыва по ID
@router.get("/reviews/{review_id}", response_model=Review)
async def read_review(
        review_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_review = await get_review(session, review_id=review_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review


# Получение отзывов для книги
@router.get("/books/{book_id}/reviews", response_model=dict)
async def read_reviews_for_book(
        book_id: int,
        skip: int = 0,
        limit: int = 10,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_reviews_for_book(session, book_id=book_id, skip=skip, limit=limit)


# Обновление отзыва
@router.put("/reviews/{review_id}", response_model=Review)
async def update_existing_review(
        review_id: int,
        review: ReviewUpdate,
        session: AsyncSession = Depends(session_dependency)
):
    db_review = await update_review(session, review_id=review_id, review=review)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review


# Удаление отзыва
@router.delete("/reviews/{review_id}", response_model=Review)
async def delete_existing_review(
        review_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_review = await delete_review(session, review_id=review_id)
    if db_review is None:
        raise HTTPException(status_code=404, detail="Review not found")
    return db_review
