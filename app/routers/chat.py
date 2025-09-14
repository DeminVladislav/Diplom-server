from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from app.dependency import session_dependency
from app.models import User, ChatParticipant
from app.schemas.chat import ChatCreate, Chat
from app.schemas.message import MessageCreate, Message
from app.crud.chat import create_chat, get_chat, get_chats, delete_chat, get_chat_by_users, get_chat_by_user
from app.crud.message import create_message, get_messages
from app.utils import get_current_user

router = APIRouter()


# Создание чата
@router.post("/chats/", response_model=Chat)
async def create_new_chat(
        chat: ChatCreate,
        session: AsyncSession = Depends(session_dependency)
):
    return await create_chat(session, chat)


# Получение чата по ID
@router.get("/chats/{chat_id}", response_model=Chat)
async def read_chat(
        chat_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_chat = await get_chat(session, chat_id=chat_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db_chat


# Получение списка чатов с пагинацией
@router.get("/chats/", response_model=dict)
async def read_chats(
        skip: int = 0,
        limit: int = 10,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_chats(session, skip=skip, limit=limit)


# Удаление чата
@router.delete("/chats/{chat_id}", response_model=Chat)
async def delete_existing_chat(
        chat_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    db_chat = await delete_chat(session, chat_id=chat_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db_chat


# Отправка сообщения
@router.post("/messages/", response_model=Message)
async def send_message(
        message: MessageCreate,
        sender_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    return await create_message(session, message, sender_id)


# Получение сообщений в чате
@router.get("/chats/{chat_id}/messages", response_model=list[Message])
async def read_messages(
        chat_id: int,
        session: AsyncSession = Depends(session_dependency)
):
    return await get_messages(session, chat_id=chat_id)


# WebSocket для чата
@router.websocket("/chats/{chat_id}/ws")
async def websocket_chat(websocket: WebSocket, chat_id: int, session: AsyncSession = Depends(session_dependency)):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()

            # Сохраняем сообщение в БД
            message = MessageCreate(
                content=data["content"],
                chat_id=chat_id
            )
            db_message = await create_message(session, message, data["sender_id"])

            # Отправляем сообщение всем участникам
            response = {
                "id": db_message.id,
                "content": db_message.content,
                "sender_id": db_message.sender_id,
                "chat_id": db_message.chat_id,
                "sent_at": db_message.sent_at.isoformat()
            }
            await websocket.send_json(response)

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close()


@router.get("/chats/me/", response_model=list[Chat])
async def get_my_chats(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(session_dependency)
):
    return await get_chat_by_user(session, current_user.id)


@router.get("/chats/{user1_id}/{user2_id}", response_model=list[Chat])
async def get_chat_between_users(user1_id: int,
                                 user2_id: int,
                                 session: AsyncSession = Depends(session_dependency)):
    db_chat = await get_chat_by_users(session, user1_id=user1_id, user2_id=user2_id)
    if db_chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return db_chat

