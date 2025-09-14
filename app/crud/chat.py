from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import func, delete
from sqlalchemy.orm import joinedload, noload

from app.models import Chat, ChatParticipant, Message
from app.schemas.chat import ChatCreate, ChatUpdate
from app.schemas.chat import Chat as chat_schema


# Создание чата
async def create_chat(db: AsyncSession, chat: ChatCreate):
    db_chat = Chat()
    db.add(db_chat)
    await db.commit()
    await db.refresh(db_chat)

    # Добавляем участников
    for user_id in chat.participant_ids:
        db_participant = ChatParticipant(chat_id=db_chat.id, user_id=user_id)
        db.add(db_participant)

    await db.commit()

    # Повторно загружаем чат с участниками
    result = await db.execute(
        select(Chat)
        .options(
            joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
            joinedload(Chat.messages).joinedload(Message.sender).noload('*')
        )
        .where(Chat.id == db_chat.id)
    )
    db_chat = result.unique().scalars().first()
    return chat_schema.model_validate(db_chat)


# Получение чата по ID
async def get_chat(db: AsyncSession, chat_id: int):
    result = await db.execute(
        select(Chat)
        .options(
            joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
            joinedload(Chat.messages).joinedload(Message.sender).noload('*')
        )
        .where(Chat.id == chat_id)
    )
    db_chat = result.unique().scalars().first()
    return db_chat


# Получение списка чатов с пагинацией
async def get_chats(db: AsyncSession, skip: int = 0, limit: int = 10):
    result = await db.execute(
        select(Chat)
        .options(
            joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
            joinedload(Chat.messages).joinedload(Message.sender).noload('*')
        )
        .offset(skip)
        .limit(limit)
    )
    chats = result.unique().scalars().all()
    chats = [chat_schema.model_validate(chat) for chat in chats]

    total = await db.execute(select(func.count()).select_from(Chat))
    total = total.scalar()

    return {"items": chats, "total": total, "skip": skip, "limit": limit}


# Обновление чата
async def update_chat(db: AsyncSession, chat_id: int, chat: ChatUpdate):
    db_chat = await get_chat(db, chat_id)
    if db_chat:
        if chat.participant_ids is not None:
            # Удаляем старых участников
            await db.execute(delete(ChatParticipant).where(ChatParticipant.chat_id == chat_id))
            # Добавляем новых участников
            for user_id in chat.participant_ids:
                db_participant = ChatParticipant(chat_id=chat_id, user_id=user_id)
                db.add(db_participant)
        await db.commit()
        await db.refresh(db_chat)

        # Обновлённый чат с отношениями
        result = await db.execute(
            select(Chat)
            .options(
                joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
                joinedload(Chat.messages).joinedload(Message.sender).noload('*')
            )
            .where(Chat.id == chat_id)
        )
        db_chat = result.unique().scalars().first()

    return chat_schema.model_validate(db_chat) if db_chat else None


# Удаление чата
async def delete_chat(db: AsyncSession, chat_id: int):
    db_chat = await get_chat(db, chat_id)
    await db.delete(db_chat)
    await db.commit()
    return None


# Поиск чата по 2 участникам
async def get_chat_by_users(db: AsyncSession, user1_id: int, user2_id: int):
    subquery = (
        select(ChatParticipant.chat_id)
        .where(ChatParticipant.user_id.in_([user1_id, user2_id]))
        .group_by(ChatParticipant.chat_id)
        .having(func.count(ChatParticipant.chat_id) == 2)
    )

    result = await db.execute(
        select(Chat)
        .options(
            joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
            joinedload(Chat.messages).joinedload(Message.sender).noload('*')
        )
        .where(Chat.id.in_(subquery))
    )
    chats = result.unique().scalars().all()
    chats = [chat_schema.model_validate(chat) for chat in chats]
    return chats


async def get_chat_by_user(db: AsyncSession, user_id: int):
    stmt = (
        select(Chat)
        .options(
            joinedload(Chat.participants).joinedload(ChatParticipant.user).noload('*'),
            joinedload(Chat.messages).joinedload(Message.sender).noload('*')
        )
        .join(ChatParticipant)
        .where(ChatParticipant.user_id == user_id)
    )
    result = await db.execute(stmt)
    chats = result.unique().scalars().all()
    chats = [chat_schema.model_validate(chat) for chat in chats]
    return chats
