from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, delete
from sqlalchemy.orm import joinedload, noload

from app.models import User, Review
from app.schemas.user import UserCreate, UserUpdate
from app.schemas.user import User as User_scheme


# Создание пользователя
async def create_user(db: AsyncSession, user: UserCreate):
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=user.hashed_password,
        is_admin=user.is_admin
    )
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    result = await db.execute(select(User)
                              .options(joinedload(User.favorite_books, innerjoin=False).noload('*'))
                              .filter(User.id == db_user.id))
    db_user = result.scalars().first()
    return db_user


# Получение пользователя по ID
async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(select(User)
                              .options(noload(User.favorite_books))
                              .filter(User.id == user_id))
    return result.unique().scalars().first()


# Получение пользователя по email
async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(User)
                              .options(noload(User.favorite_books))
                              .filter(User.email == email))
    return result.unique().scalars().first()


# Получение списка пользователей с пагинацией
async def get_users(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(select(User)
                              .options(noload(User.favorite_books))
                              .offset(skip).limit(limit))
    users = result.unique().scalars().all()
    users = [User_scheme.model_validate(user) for user in users]
    total = await db.execute(select(func.count()).select_from(User))
    total = total.scalar()
    return {"items": users, "total": total, "skip": skip, "limit": limit}


# Обновление пользователя
async def update_user(db: AsyncSession, user_id: int, user: UserUpdate):
    result = await db.execute(select(User)
                              .options(noload(User.favorite_books))
                              .filter(User.id == user_id))
    db_user = result.unique().scalars().first()
    if db_user:
        if user.username is not None:
            db_user.username = user.username
        if user.is_admin is not None:
            db_user.is_admin = user.is_admin
        await db.commit()
        await db.refresh(db_user)
    return db_user


# Удаление пользователя
async def delete_user(db: AsyncSession, user_id: int):
    db_user = await get_user(db, user_id)
    if db_user:
        await db.execute(
            delete(Review)
            .where(Review.user_id == user_id)
        )
        await db.delete(db_user)
        await db.commit()
    return db_user
