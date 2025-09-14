import bcrypt
import jwt
from datetime import datetime, UTC, timedelta

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from .crud.user import get_user_by_email
from .schemas.token import TokenData, Token

import settings


def create_access_token(data: dict, private_key: str = settings.private_key.read_text(),
                 expire_min: int = settings.access_token_expire_minutes,
                 algorithm: str = settings.algorithm,):
    to_encode = data.copy()
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=expire_min)
    to_encode.update(exp=expire, iat=now)
    encoded_jwt = jwt.encode(
        to_encode,
        private_key,
        algorithm=algorithm
    )
    return encoded_jwt


# Функция для создания refresh токена
def create_refresh_token(data: dict, private_key: str = settings.private_key.read_text(),
                 expire_days: int = settings.refresh_token_expire_days,
                 algorithm: str = settings.algorithm,):
    to_encode = data.copy()
    now = datetime.now(UTC)
    expire = now + timedelta(days=expire_days)
    to_encode.update(exp=expire, iat=now)
    encoded_jwt = jwt.encode(
        to_encode,
        private_key,
        algorithm=algorithm
    )
    return encoded_jwt


def decode_token(token: str | None,
                 public_key: str = settings.public_key.read_text(),
                 algorithm: str = settings.algorithm) -> dict:
    decoded = jwt.decode(token, public_key, algorithms=algorithm)
    return decoded


def hash_password(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())


def validate_password(password: str, hashed_password: bytes):
    return bcrypt.checkpw(password.encode(), hashed_password)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: AsyncSession = Depends(session_dependency)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        if payload is None:
            raise credentials_exception
        email = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(username=email)
    except:
        raise credentials_exception
    user = await get_user_by_email(db, email=token_data.username)
    if user is None:
        raise credentials_exception
    return user
