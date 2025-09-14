from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.schemas.user import UserCreate, UserUpdate, User
from app.crud.user import create_user, get_user, get_users, update_user, delete_user
from app.utils import hash_password, get_current_user
from app.models import User as user_model


router = APIRouter()


# Создание пользователя
@router.post("/users/", response_model=User)
async def create_new_user(user: UserCreate, session: AsyncSession = Depends(session_dependency)):
    user.hashed_password = hash_password(user.hashed_password)
    return await create_user(session, user)


# Получение пользователя по ID
@router.get("/users/{user_id}", response_model=User)
async def read_user(
        user_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_user = await get_user(session, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


# Получение списка пользователей с пагинацией
@router.get("/users/", response_model=dict)
async def read_users(
        skip: int = 0,
        limit: int = 10,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_users(session, skip=skip, limit=limit)


# Обновление пользователя
@router.put("/users/{user_id}", response_model=User)
async def update_existing_user(
        user_id: int,
        user: UserUpdate,
        session: AsyncSession = Depends(session_dependency)
):
    db_user = await update_user(session, user_id=user_id, user=user)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


# Удаление пользователя
@router.delete("/users/{user_id}", response_model=User)
async def delete_existing_user(
        user_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_user = await delete_user(session, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.get("/users/me/",  response_model=User)
async def read_current_user(
    current_user: user_model = Depends(get_current_user),
    session: AsyncSession = Depends(session_dependency)
):
    db_user = await get_user(session, user_id=current_user.id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

