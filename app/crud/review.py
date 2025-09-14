from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, noload

from app.models import Review
from app.schemas.review import ReviewCreate, ReviewUpdate
from app.schemas.review import Review as review_schema


# Создание отзыва
async def create_review(db: AsyncSession, review: ReviewCreate, user_id: int):
    db_review = Review(
        content=review.content,
        rating=review.rating,
        user_id=user_id,
        book_id=review.book_id
    )
    db.add(db_review)
    await db.commit()
    await db.refresh(db_review)
    result = await db.execute(select(Review)
                              .options(joinedload(Review.book, innerjoin=False).noload('*'))
                              .options(joinedload(Review.user, innerjoin=False).noload('*'))
                              .filter(Review.id == db_review.id))
    db_review = result.scalars().first()
    return db_review


# Получение отзыва по ID
async def get_review(db: AsyncSession, review_id: int):
    result = await db.execute(select(Review)
                              .options(noload(Review.book))
                              .options(joinedload(Review.user, innerjoin=False).noload('*'))
                              .filter(Review.id == review_id))
    return result.unique().scalars().first()


# Получение отзывов для книги
async def get_reviews_for_book(db: AsyncSession, book_id: int, skip: int = 0, limit: int = 10):
    result = await db.execute(select(Review)
                              .options(noload(Review.book))
                              .options(joinedload(Review.user, innerjoin=False).noload('*'))
                              .filter(Review.book_id == book_id)
                              .offset(skip).limit(limit))
    reviews = result.unique().scalars().all()
    reviews = [review_schema.model_validate(review) for review in reviews]
    total = await db.execute(select(func.count()).filter(Review.book_id == book_id))
    total = total.scalar()
    return {"items": reviews, "total": total, "skip": skip, "limit": limit}


# Обновление отзыва
async def update_review(db: AsyncSession, review_id: int, review: ReviewUpdate):
    db_review = await get_review(db, review_id)
    if db_review:
        if review.content is not None:
            db_review.content = review.content
        if review.rating is not None:
            db_review.rating = review.rating
        await db.commit()
        await db.refresh(db_review)
    return db_review


# Удаление отзыва
async def delete_review(db: AsyncSession, review_id: int):
    db_review = await get_review(db, review_id)
    if db_review:
        await db.delete(db_review)
        await db.commit()
    return db_review
