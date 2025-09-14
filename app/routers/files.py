from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
import os
from pathlib import Path
from datetime import datetime
from app.dependency import session_dependency
from app.models import Author, Book
from app.crud.author import get_author
from app.crud.book import get_book

router = APIRouter()

# Конфигурация
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf'}
MAX_FILE_SIZE = 10 * 1024 * 1024
MAX_PDF_SIZE = 10 * 1024 * 1024


def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_filename(entity_type: str, entity_id: int, original_filename: str) -> str:
    ext = original_filename.split('.')[-1]
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"{entity_type}_{entity_id}_{timestamp}.{ext}"


@router.get("/uploads/authors/{filename}")
async def get_author_image(filename: str):
    file_path = UPLOAD_DIR / "authors" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)


@router.get("/uploads/books/image/{filename}")
async def get_book_image(filename: str):
    file_path = UPLOAD_DIR / "books" / "image" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(file_path)


@router.get("/uploads/books/text/{filename}")
async def get_book_pdf(filename: str):
    file_path = UPLOAD_DIR / "books" / "text" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF not found")
    return FileResponse(
        file_path,
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename={filename}"}
    )


@router.get("/uploads/user_books_pdf/{filename}")
async def get_book_pdf(filename: str):
    file_path = UPLOAD_DIR / "user_books_pdf" / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF not found")
    return FileResponse(
        file_path,
        media_type="application/pdf",
        headers={"Content-Disposition": f"inline; filename={filename}"}
    )
