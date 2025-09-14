from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.schemas.book import BookCreate, BookUpdate, Book
from app.crud.book import create_book, get_book, get_books, update_book, delete_book

router = APIRouter()


# Создание книги
@router.post("/books/", response_model=Book)
async def create_new_book(
        book: BookCreate,
        session: AsyncSession = Depends(session_dependency)
):
    return await create_book(session, book)


# Получение книги по ID
@router.get("/books/{book_id}", response_model=Book)
async def read_book(
        book_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_book = await get_book(session, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book


# Получение списка книг с пагинацией
@router.get("/books/", response_model=dict)
async def read_books(
        skip: int = 0,
        limit: int = 10,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_books(session, skip=skip, limit=limit)


# Обновление книги
@router.put("/books/{book_id}", response_model=Book)
async def update_existing_book(
        book_id: int,
        book: BookUpdate,
        session: AsyncSession = Depends(session_dependency)
):
    db_book = await update_book(session, book_id=book_id, book=book)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book


# Удаление книги
@router.delete("/books/{book_id}", response_model=Book)
async def delete_existing_book(
        book_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_book = await delete_book(session, book_id=book_id)
    if db_book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return db_book
