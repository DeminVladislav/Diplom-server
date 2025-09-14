from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.dependency import session_dependency
from app.schemas.book import Book
from app.schemas.userbook import UserBook, UserBookCreate, UserBookUpdate
from app.crud.userbook import (
    create_user_book,
    get_user_book,
    get_user_books,
    update_user_book,
    delete_user_book, approve_user_book, reject_user_book
)
from app.utils import get_current_user
from app.models import User

router = APIRouter()


@router.post("/", response_model=UserBook)
async def create_new_user_book(
        title: str = Form(...),
        description: Optional[str] = Form(None),
        publication_year: Optional[int] = Form(None),
        authors_info: Optional[str] = Form(None),
        genres_info: Optional[str] = Form(None),
        pdf_file: Optional[UploadFile] = File(None),
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    user_book_data = UserBookCreate(
        title=title,
        description=description,
        publication_year=publication_year,
        authors_info=authors_info,
        genres_info=genres_info,
        sender_id=current_user.id
    )
    return await create_user_book(session, user_book_data, pdf_file)


@router.get("/{user_book_id}", response_model=UserBook)
async def read_user_book(
        user_book_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_user_book = await get_user_book(session, user_book_id=user_book_id)
    if db_user_book is None:
        raise HTTPException(status_code=404, detail="User book not found")
    return db_user_book


@router.get("/", response_model=dict)
async def read_user_books(
        skip: int = 0,
        limit: int = 10,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_user_books(session, skip=skip, limit=limit)


@router.put("/{user_book_id}", response_model=UserBook)
async def update_existing_user_book(
        user_book_id: int,
        title: Optional[str] = Form(None),
        description: Optional[str] = Form(None),
        publication_year: Optional[int] = Form(None),
        authors_info: Optional[str] = Form(None),
        genres_info: Optional[str] = Form(None),
        pdf_file: Optional[UploadFile] = File(None),
        session: AsyncSession = Depends(session_dependency)
):
    user_book_data = UserBookUpdate(
        title=title,
        description=description,
        publication_year=publication_year,
        authors_info=authors_info,
        genres_info=genres_info
    )
    db_user_book = await update_user_book(
        session,
        user_book_id=user_book_id,
        user_book=user_book_data,
        pdf_file=pdf_file
    )
    if db_user_book is None:
        raise HTTPException(status_code=404, detail="User book not found")
    return db_user_book


@router.delete("/{user_book_id}", response_model=UserBook)
async def delete_existing_user_book(
        user_book_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_user_book = await delete_user_book(session, user_book_id=user_book_id)
    if db_user_book is None:
        raise HTTPException(status_code=404, detail="User book not found")
    return db_user_book


@router.get("/download/{user_book_id}")
async def download_user_book_pdf(
        user_book_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_user_book = await get_user_book(session, user_book_id)
    if not db_user_book or not db_user_book.pdf_url:
        raise HTTPException(status_code=404, detail="PDF not found")

    file_path = Path("uploads/user_books_pdf") / db_user_book.pdf_url.split('/')[-1]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF file not found")

    return FileResponse(
        file_path,
        filename=db_user_book.title + ".pdf",
        media_type="application/pdf"
    )


@router.post("/{user_book_id}/approve", response_model=Book)
async def approve_user_book_route(
        user_book_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Only admin can approve books")

    book = await approve_user_book(
        session,
        user_book_id,
    )

    if not book:
        raise HTTPException(status_code=404, detail="User book not found")

    return book


@router.post("/{user_book_id}/reject", response_model=dict)
async def reject_user_book_route(
        user_book_id: int,
        current_user: User = Depends(get_current_user),
        session: AsyncSession = Depends(session_dependency)
):
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Only admin can reject books")

    await reject_user_book(
        session,
        user_book_id,
    )
    return {
        "message": "Book rejected successfully",
    }
