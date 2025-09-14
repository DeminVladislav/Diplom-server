from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.schemas.author import AuthorCreate, AuthorUpdate, Author
from app.crud.author import create_author, get_author, get_authors, update_author, delete_author

router = APIRouter()


# Создание автора
@router.post("/authors/", response_model=Author)
async def create_new_author(
    author: AuthorCreate,
    session: AsyncSession = Depends(session_dependency)
):
    new_author = await create_author(session, author)
    return new_author


# Получение автора по ID
@router.get("/authors/{author_id}", response_model=Author)
async def read_author(
    author_id: int,
    session: AsyncSession = Depends(session_dependency)
):
    db_author = await get_author(session, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author


# Получение списка авторов с пагинацией
@router.get("/authors/", response_model=dict)
async def read_authors(
    skip: int = 0,
    limit: int = 10,
    session: AsyncSession = Depends(session_dependency)
):
    return await get_authors(session, skip=skip, limit=limit)


# Обновление автора
@router.put("/authors/{author_id}", response_model=Author)
async def update_existing_author(
    author_id: int,
    author: AuthorUpdate,
    session: AsyncSession = Depends(session_dependency)
):
    db_author = await update_author(session, author_id=author_id, author=author)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author


# Удаление автора
@router.delete("/authors/{author_id}", response_model=Author)
async def delete_existing_author(
    author_id: int,
    session: AsyncSession = Depends(session_dependency)
):
    db_author = await delete_author(session, author_id=author_id)
    if db_author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return db_author