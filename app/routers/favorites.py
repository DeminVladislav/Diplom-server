from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import noload, joinedload
from sqlalchemy.testing.config import options
from app.schemas.book import Book as book_schema

from app.dependency import session_dependency
from app.models import User
from app.models import Book as book_model
from app.models import UserLibraryAssociation
from app.schemas.book import Book
from app.utils import get_current_user

router = APIRouter()


# Добавление книги в избранное
@router.post("/users/favorites/{book_id}", response_model=dict)
async def add_to_favorites(
        book_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    user_id = current_user.id
    user = await session.execute(select(User).
                                 options(noload(User.favorite_books)).
                                 filter(User.id == user_id))
    user = user.unique().scalars().first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    book = await session.execute(select(book_model).
                                 options(
        noload(book_model.authors),
        noload(book_model.genres),
        noload(book_model.reviews), )
                                 .filter(book_model.id == book_id))
    book = book.unique().scalars().first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    favorite = await session.execute(select(UserLibraryAssociation).filter(
        UserLibraryAssociation.user_id == user_id,
        UserLibraryAssociation.book_id == book_id
    ))
    favorite = favorite.scalars().first()
    if favorite:
        raise HTTPException(status_code=404, detail="Already in favorite")
    db_favorite = UserLibraryAssociation(user_id=user_id, book_id=book_id)
    session.add(db_favorite)
    await session.commit()
    return {"status": "success"}


# Удаление книги из избранного
@router.delete("/users/favorites/{book_id}", response_model=dict)
async def remove_from_favorites(
        book_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    user_id = current_user.id
    db_favorite = await session.execute(
        select(UserLibraryAssociation).filter(
            UserLibraryAssociation.user_id == user_id,
            UserLibraryAssociation.book_id == book_id
        )
    )
    db_favorite = db_favorite.scalars().first()
    if not db_favorite:
        raise HTTPException(status_code=404, detail="Favorite not found")
    await session.delete(db_favorite)
    await session.commit()
    return {"status": "success"}


@router.get("/users/favorites/{book_id}/check", response_model=dict)
async def check_favorite_status(
        book_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    user_id = current_user.id

    # Проверяем существование книги
    book = await session.execute(
        select(book_model).filter(book_model.id == book_id)
    )
    if not book.scalars().first():
        raise HTTPException(status_code=404, detail="Book not found")

    # Проверяем, есть ли связь в UserLibraryAssociation
    favorite = await session.execute(
        select(UserLibraryAssociation).filter(
            UserLibraryAssociation.user_id == user_id,
            UserLibraryAssociation.book_id == book_id
        )
    )
    favorite = favorite.scalars().first()

    return {"is_favorite": favorite is not None}


@router.get("/users/favorites/", response_model=list)
async def get_user_favorites(
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    favorites = await session.execute(
        select(book_model)
        .join(UserLibraryAssociation)
        .options(
            joinedload(book_model.authors, innerjoin=False).noload('*'),
            joinedload(book_model.genres, innerjoin=False).noload('*'),
            noload(book_model.reviews)
        )
        .where(UserLibraryAssociation.user_id == current_user.id)
    )
    books = favorites.unique().scalars().all()
    books = [book_schema.model_validate(book) for book in books]
    return books
