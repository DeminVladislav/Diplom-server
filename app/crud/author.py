from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, delete
from sqlalchemy.orm import joinedload, noload, defaultload

from app.models import Author as Author_model, BookAuthorAssociation
from app.models import Book
from app.schemas.author import AuthorCreate, AuthorUpdate, Author


# Создание автора
async def create_author(db: AsyncSession, author: AuthorCreate):
    db_author = Author_model(
        name=author.name,
        biography=author.biography,
        image_url=author.image_url
    )
    for book_id in author.book_ids:
        # Выполняем запрос на получение книги
        result = await db.execute(select(Book).filter(Book.id == book_id))
        book = result.scalars().first()
        if book:  # Проверяем, существует ли книга
            db_author.books.append(book)
    db.add(db_author)
    await db.commit()
    await db.refresh(db_author)
    result = await db.execute(select(Author_model)
                              .options(joinedload(Author_model.books, innerjoin=False).noload('*'))
                              .filter(Author_model.id == db_author.id))
    db_author = result.scalars().first()
    return db_author


# Получение автора по ID
async def get_author(db: AsyncSession, author_id: int):
    result = await db.execute(select(Author_model)
                              .options(joinedload(Author_model.books).options(joinedload(Book.genres).noload('*')
                                                                              , noload(Book.reviews)
                                                                              , noload(Book.users_who_favorited)
                                                                              , noload(Book.authors)
                                                                              )
                                       )
                              .filter(Author_model.id == author_id))
    return result.unique().scalars().first()


# Получение списка авторов с пагинацией
async def get_authors(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(
        select(Author_model)
        .options(noload(Author_model.books))
        .offset(skip)
        .limit(limit)
    )
    authors = result.unique().scalars().all()
    authors_response = [Author.model_validate(author) for author in authors]
    return {
        "items": authors_response,
        "skip": skip,
        "limit": limit
    }


# Обновление автора
async def update_author(db: AsyncSession, author_id: int, author: AuthorUpdate):
    db_author = await get_author(db, author_id)
    if db_author:
        if author.name is not None:
            db_author.name = author.name
        if author.biography is not None:
            db_author.biography = author.biography
        if author.image_url is not None:
            db_author.image_url = author.image_url
        await db.commit()
        await db.refresh(db_author)
    return db_author


# Удаление автора
async def delete_author(db: AsyncSession, author_id: int):
    db_author = await get_author(db, author_id)
    if db_author:
        await db.execute(
            delete(BookAuthorAssociation)
            .where(BookAuthorAssociation.author_id == author_id)
        )
        await db.delete(db_author)
        await db.commit()
    return db_author


async def search_authors(db: AsyncSession, name: str):
    result = await db.execute(
        select(Author_model)
        .where(Author_model.name.ilike(f"%{name}%"))
        .options(noload(Author_model.books))
    )
    author = result.unique().scalars().first()
    if author:
        return author.id
    else:
        return None
