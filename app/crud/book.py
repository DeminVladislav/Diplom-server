from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, delete
from sqlalchemy.orm import joinedload, noload
from app.models import Book, BookAuthorAssociation, BookGenreAssociation, Review
from app.models import Author
from app.models import Genre
from app.schemas.book import BookCreate, BookUpdate
from app.schemas.book import Book as book_schema


# Создание книги
async def create_book(db: AsyncSession, book: BookCreate):
    db_book = Book(
        title=book.title,
        description=book.description,
        publication_year=book.publication_year,
        image_url=book.image_url,
        text_url=book.text_url
    )

    # Добавляем авторов
    for author_id in book.author_ids:
        author = await db.execute(select(Author).filter(Author.id == author_id))
        author = author.scalars().first()
        if author:
            db_book.authors.append(author)

    # Добавляем жанры
    for genre_id in book.genre_ids:
        genre = await db.execute(select(Genre).filter(Genre.id == genre_id))
        genre = genre.scalars().first()
        if genre:
            db_book.genres.append(genre)
    db.add(db_book)
    await db.commit()
    await db.refresh(db_book)
    result = await db.execute(select(Book).
                              options(joinedload(Book.authors, innerjoin=False).noload('*')).
                              options(joinedload(Book.genres, innerjoin=False).noload('*')).
                              options(joinedload(Book.reviews, innerjoin=False).noload('*')).
                              filter(Book.id == db_book.id))
    db_book = result.scalars().first()
    return db_book


# Получение книги по ID
async def get_book(db: AsyncSession, book_id: int):
    result = await db.execute(select(Book).
                              options(joinedload(Book.authors, innerjoin=False).noload('*')).
                              options(joinedload(Book.genres, innerjoin=False).noload('*')).
                              options(joinedload(Book.reviews).joinedload(Review.user) .noload('*')).
                              filter(Book.id == book_id))
    return result.scalars().first()


# Получение списка книг с пагинацией
async def get_books(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(select(Book)
                              .options(joinedload(Book.authors, innerjoin=False).noload('*'))
                              .options(joinedload(Book.genres, innerjoin=False).noload('*'))
                              .options(noload(Book.reviews))
                              .offset(skip).limit(limit))
    books = result.unique().scalars().all()
    books = [book_schema.model_validate(book) for book in books]
    total = await db.execute(select(func.count()).select_from(Book))
    total = total.scalar()
    return {"items": books, "total": total, "skip": skip, "limit": limit}


# Обновление книги
async def update_book(db: AsyncSession, book_id: int, book: BookUpdate):
    db_book = await get_book(db, book_id)
    if db_book:
        if book.title is not None:
            db_book.title = book.title
        if book.description is not None:
            db_book.description = book.description
        if book.publication_year is not None:
            db_book.publication_year = book.publication_year
        if book.image_url is not None:
            db_book.image_url = book.image_url
        if book.text_url is not None:
            db_book.text_url = book.text_url

        # Обновляем авторов, если переданы
        if book.author_ids is not None:
            db_book.authors.clear()
            for author_id in book.author_ids:
                author = await db.execute(select(Author).filter(Author.id == author_id))
                author = author.scalars().first()
                if author:
                    db_book.authors.append(author)

        # Обновляем жанры, если переданы
        if book.genre_ids is not None:
            db_book.genres.clear()
            for genre_id in book.genre_ids:
                genre = await db.execute(select(Genre).filter(Genre.id == genre_id))
                genre = genre.scalars().first()
                if genre:
                    db_book.genres.append(genre)

        await db.commit()
        await db.refresh(db_book)
        result = await db.execute(select(Book).
                                  options(joinedload(Book.authors, innerjoin=False).noload('*')).
                                  options(joinedload(Book.genres, innerjoin=False).noload('*')).
                                  options(joinedload(Book.reviews, innerjoin=False).noload('*')).
                                  filter(Book.id == db_book.id))
        db_book = result.scalars().first()
    return db_book


# Удаление книги
async def delete_book(db: AsyncSession, book_id: int):
    db_book = await get_book(db, book_id)
    if not db_book:
        return None

    await db.delete(db_book)
    await db.commit()

    return db_book
