import shutil
from typing import Optional

from fastapi import UploadFile
from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, noload
from pathlib import Path

from app.crud.author import search_authors
from app.crud.book import create_book
from app.crud.genre import search_genres
from app.models import UserBook as UserBookModel
from app.schemas.book import BookCreate
from app.schemas.userbook import UserBookCreate, UserBookUpdate, UserBook


UPLOAD_DIR = Path("uploads")
USER_BOOKS_PDF_DIR = UPLOAD_DIR / "user_books_pdf"
USER_BOOKS_PDF_DIR.mkdir(parents=True, exist_ok=True)


async def save_user_book_pdf(file: UploadFile) -> str:
    filename = f"userbook_{file.filename}"
    file_path = USER_BOOKS_PDF_DIR / filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return f"/uploads/user_books_pdf/{filename}"


async def create_user_book(db: AsyncSession, user_book: UserBookCreate, pdf_file: Optional[UploadFile] = None):
    pdf_url = await save_user_book_pdf(pdf_file) if pdf_file else None
    db_user_book = UserBookModel(
        title=user_book.title,
        description=user_book.description,
        publication_year=user_book.publication_year,
        authors_info=user_book.authors_info,
        genres_info=user_book.genres_info,
        pdf_url=pdf_url,
        sender_id=user_book.sender_id
    )
    db.add(db_user_book)
    await db.commit()
    await db.refresh(db_user_book)
    result = await db.execute(select(UserBookModel).
                              options(joinedload(UserBookModel.send_by, innerjoin=False).noload('*')).
                              filter(UserBookModel.id == db_user_book.id))
    db_user_book = result.scalars().first()
    return db_user_book


async def get_user_book(db: AsyncSession, user_book_id: int):
    result = await db.execute(
        select(UserBookModel)
        .options(joinedload(UserBookModel.send_by, innerjoin=False).noload('*'))
        .where(UserBookModel.id == user_book_id)
    )
    return result.scalars().first()


async def get_user_books(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(
        select(UserBookModel)
        .options(joinedload(UserBookModel.send_by, innerjoin=False).noload('*'))
        .offset(skip)
        .limit(limit)
    )
    books = result.unique().scalars().all()
    books = [UserBook.model_validate(book) for book in books]
    total = await db.execute(select(func.count()).select_from(UserBookModel))
    total = total.scalar()
    return {"items": books, "total": total, "skip": skip, "limit": limit}


async def update_user_book(db: AsyncSession, user_book_id: int, user_book: UserBookUpdate,
                           pdf_file: Optional[UploadFile] = None):
    db_user_book = await get_user_book(db, user_book_id)
    if db_user_book:
        if user_book.title is not None:
            db_user_book.title = user_book.title
        if user_book.description is not None:
            db_user_book.description = user_book.description
        if user_book.publication_year is not None:
            db_user_book.publication_year = user_book.publication_year
        if user_book.authors_info is not None:
            db_user_book.authors_info = user_book.authors_info
        if user_book.genres_info is not None:
            db_user_book.genres_info = user_book.genres_info
        if pdf_file:
            # Удаляем старый файл, если он есть
            if db_user_book.pdf_url:
                old_file = USER_BOOKS_PDF_DIR / db_user_book.pdf_url.split('/')[-1]
                if old_file.exists():
                    old_file.unlink()
            # Сохраняем новый файл
            db_user_book.pdf_url = await save_user_book_pdf(pdf_file)
        await db.commit()
        await db.refresh(db_user_book)
        result = await db.execute(select(UserBookModel).
                                  options(joinedload(UserBookModel.send_by, innerjoin=False).noload('*')).
                                  filter(UserBookModel.id == db_user_book.id))
        db_user_book = result.scalars().first()
    return db_user_book


async def delete_user_book(db: AsyncSession, user_book_id: int):
    db_user_book = await get_user_book(db, user_book_id)
    if db_user_book:
        if db_user_book.pdf_url:
            file_path = USER_BOOKS_PDF_DIR / db_user_book.pdf_url.split('/')[-1]
            if file_path.exists():
                file_path.unlink()
        await db.delete(db_user_book)
        await db.commit()
    return db_user_book


async def approve_user_book(
        db: AsyncSession,
        user_book_id: int,
):
    db_user_book = await get_user_book(db, user_book_id)
    if not db_user_book:
        return None
    authors_id = []
    if db_user_book.authors_info:
        author_names = [name.strip() for name in db_user_book.authors_info.split(",") if name.strip()]
        for name in author_names:
            authors = await search_authors(db, name=name)
            if authors:
                authors_id.append(authors)
    genres_id = []
    if db_user_book.genres_info:
        genre_names = [name.strip() for name in db_user_book.genres_info.split(",") if name.strip()]
        for name in genre_names:
            genres = await search_genres(db, name=name)
            if genres:
                genres_id.append(genres)

    book = BookCreate(
        title=db_user_book.title,
        description=db_user_book.description,
        publication_year=db_user_book.publication_year,
        author_ids=authors_id,
        genre_ids=genres_id,
        text_url=db_user_book.pdf_url
    )

    book = await create_book(db, book)
    await db.delete(db_user_book)
    await db.commit()
    return book


async def reject_user_book(
        db: AsyncSession,
        user_book_id: int,
):
    db_user_book = await get_user_book(db, user_book_id)
    if not db_user_book:
        return None
    if db_user_book.pdf_url:
        file_path = USER_BOOKS_PDF_DIR / db_user_book.pdf_url.split('/')[-1]
        if file_path.exists():
            file_path.unlink()
    await db.delete(db_user_book)
    await db.commit()

    return db_user_book

