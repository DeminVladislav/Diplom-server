from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, HTTPBearer, OAuth2PasswordBearer
from jwt import InvalidTokenError, ExpiredSignatureError
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.models import User
from app.schemas.token import Token
from app.crud.user import get_user_by_email
from app.utils import (
    decode_token,
    validate_password,
    create_access_token,
    create_refresh_token, get_current_user,
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


router = APIRouter()


def get_current_token_payload(token: str = Depends(oauth2_scheme)) -> dict:
    try:
        payload = decode_token(token=token)
    except InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"invalid token error: {e}",
        )
    return payload


# Аутентификация пользователя и генерация токенов
@router.post("/token", response_model=Token)
async def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        session: AsyncSession = Depends(session_dependency)
):
    user = await get_user_by_email(session, email=form_data.username)
    if not user or not validate_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Генерация access и refresh токенов
    access_token = create_access_token(data={"sub": user.email})
    refresh_token = create_refresh_token(data={"sub": user.email})

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


# Обновление access токена с помощью refresh токена
@router.post("/refresh", response_model=Token)
async def refresh_access_token(refresh_token: str):
    payload = decode_token(refresh_token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    email = payload.get("sub")
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Генерация нового access токена
    access_token = create_access_token(data={"sub": email})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.get("/token/status")
async def check_token_status(token: str):
    try:
        decode_token(token)
        return {"status": "active"}
    except ExpiredSignatureError:
        return {"status": "expired"}
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token",
        )


@router.get("/token/admin/")
async def check_admin(current_user: User = Depends(get_current_user)):
    is_admin = current_user.is_admin
    return is_admin

