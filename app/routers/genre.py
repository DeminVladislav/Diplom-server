from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.schemas.genre import GenreCreate, GenreUpdate, Genre
from app.crud.genre import create_genre, get_genre, get_genres, update_genre, delete_genre

router = APIRouter()

# Создание жанра
@router.post("/genres/", response_model=Genre)
async def create_new_genre(
    genre: GenreCreate,
    session: AsyncSession = Depends(session_dependency)
):
    return await create_genre(session, genre)

# Получение жанра по ID
@router.get("/genres/{genre_id}", response_model=Genre)
async def read_genre(
    genre_id: int,
    session: AsyncSession = Depends(session_dependency)
):
    db_genre = await get_genre(session, genre_id=genre_id)
    if db_genre is None:
        raise HTTPException(status_code=404, detail="Genre not found")
    return db_genre

# Получение списка жанров с пагинацией
@router.get("/genres/", response_model=dict)
async def read_genres(
    skip: int = 0,
    limit: int = 10,
    session: AsyncSession = Depends(session_dependency)
):
    return await get_genres(session, skip=skip, limit=limit)

# Обновление жанра
@router.put("/genres/{genre_id}", response_model=Genre)
async def update_existing_genre(
    genre_id: int,
    genre: GenreUpdate,
    session: AsyncSession = Depends(session_dependency)
):
    db_genre = await update_genre(session, genre_id=genre_id, genre=genre)
    if db_genre is None:
        raise HTTPException(status_code=404, detail="Genre not found")
    return db_genre

# Удаление жанра
@router.delete("/genres/{genre_id}", response_model=Genre)
async def delete_existing_genre(
    genre_id: int,
    session: AsyncSession = Depends(session_dependency)
):
    db_genre = await delete_genre(session, genre_id=genre_id)
    if db_genre is None:
        raise HTTPException(status_code=404, detail="Genre not found")
    return db_genre