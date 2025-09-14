from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, delete
from sqlalchemy.orm import joinedload, noload

from app.models import Genre, BookGenreAssociation
from app.models import Book
from app.schemas.genre import GenreCreate, GenreUpdate
from app.schemas.genre import Genre as Genre_schema


# Создание жанра
async def create_genre(db: AsyncSession, genre: GenreCreate):
    db_genre = Genre(
        name=genre.name,
        description=genre.description,
    )
    for book_id in genre.book_ids:
        # Выполняем запрос на получение книги
        result = await db.execute(select(Book).filter(Book.id == book_id))
        book = result.scalars().first()
        if book:  # Проверяем, существует ли книга
            db_genre.books.append(book)
    db.add(db_genre)
    await db.commit()
    await db.refresh(db_genre)
    result = await db.execute(select(Genre).options(joinedload(Genre.books, innerjoin=False).noload('*'))
                              .filter(Genre.id == db_genre.id))
    db_genre = result.scalars().first()
    return db_genre


# Получение жанра по ID
async def get_genre(db: AsyncSession, genre_id: int):
    result = await db.execute(select(Genre).options(noload(Genre.books)).filter(Genre.id == genre_id))
    return result.unique().scalars().first()


# Получение списка жанров с пагинацией
async def get_genres(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(
        select(Genre)
        .options(noload(Genre.books))
        .offset(skip)
        .limit(limit)
    )
    genres = result.unique().scalars().all()
    genres = [Genre_schema.model_validate(genre) for genre in genres]
    total = await db.execute(select(func.count()).select_from(Genre))
    total = total.scalar()
    return {"items": genres, "total": total, "skip": skip, "limit": limit}


# Обновление жанра
async def update_genre(db: AsyncSession, genre_id: int, genre: GenreUpdate):
    db_genre = await get_genre(db, genre_id)
    if db_genre:
        if genre.name is not None:
            db_genre.name = genre.name
        if genre.description is not None:
            db_genre.description = genre.description
        await db.commit()
        await db.refresh(db_genre)
    return db_genre


# Удаление жанра
async def delete_genre(db: AsyncSession, genre_id: int):
    db_genre = await get_genre(db, genre_id)
    if db_genre:
        await db.execute(
            delete(BookGenreAssociation)
            .where(BookGenreAssociation.genre_id == genre_id)
        )
        await db.delete(db_genre)
        await db.commit()
    return db_genre


async def search_genres(db: AsyncSession, name: str):
    result = await db.execute(
        select(Genre)
        .where(Genre.name.ilike(f"%{name}%"))
        .options(noload(Genre.books))
    )
    genre = result.unique().scalars().first()
    if genre:
        return genre.id
    else:
        return None

